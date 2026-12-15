#!/usr/bin/env python3
"""Blind pairwise evals for pattern cards — standard library only.

Quality is decided by the author, blind; LLM judges only pre-filter (CONVENTIONS.md §10).

    evals.py prepare --card romance/x --set romance [--baseline none|<card-id>] [--words 600-800]
    #   Claude subagents write <run>/<req>/A.md (from the card) and B.md (baseline) from the prompts
    evals.py judge-prompt RUN                  # <req>/judge.1.md (X=A, Y=B) and judge.2.md (X=B, Y=A)
    evals.py add RUN --judge claude --req r1 --order 1 --reply reply.json   # a Claude subagent's reply
    evals.py judge RUN [--judge MODEL ...]     # OpenRouter judges from evals/config.md, both orders
    evals.py tally RUN                         # tally.md, blind.md (for the author), key.json (hidden)
    evals.py verdict RUN --req r1 --pick 1|2|tie [--note TEXT]   # appends to evals/log.jsonl
    evals.py report [--card ID]                # author wins per card; each judge's agreement

A run lives in <library>/evals/runs/<run-id>/. Every command accepts --library (see patterns.py).
Each pair is judged in both orders; only a consistent pick counts, anything else is a tie, a missing
or unparseable reply is an error. Exit codes: 0 ok, 1 findings/failed judge, 2 usage or library error.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from envfile import load_env  # noqa: E402
from patterns import (  # noqa: E402
    LAYERS,
    Card,
    LibraryNotFound,
    hard_rules,
    parse_card,
    read_frontmatter,
    resolve_library,
)

API = "https://openrouter.ai/api/v1/chat/completions"
TRANSIENT = {408, 429, 500, 502, 503, 504, 520, 522, 524}
CLAUDE = "claude"
KEY = "OPENROUTER_API_KEY"

SCENE_RULES = """Write one scene of {words} words in the language of the request.
Invent the people and the details; do not reuse names or situations from any example.
Show, do not explain. No title, no commentary — only the scene."""

JUDGE_SYSTEM = """You compare two scenes written for the same request. Read both as a demanding \
reader of fiction would. Answer every checklist question, then pick the better scene overall. \
Reply with JSON only:
{"winner": "X" | "Y" | "tie", "checks": {"<question>": "X" | "Y" | "both" | "neither"}, \
"reason": "<one sentence>"}"""


# ---------------------------------------------------------------- run set-up

def read_set(library: Path, set_type: str) -> dict[str, str]:
    path = library / "evals" / "sets" / f"{set_type}.md"
    requests: dict[str, str] = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            requests[current] = ""
        elif current is not None:
            requests[current] += line + "\n"
    return {k: v.strip() for k, v in requests.items()}


def card_text(card: Card) -> str:
    """The card's layers as the drafter sees them; anchors are marked as examples only."""
    out = []
    for key, head in LAYERS:
        items = card.layers.get(key, [])
        if key == "anchors":
            head += " (examples of the sound — never copy them)"
        elif key == "moves":
            head += " (quotes show the technique — never copy them)"
        out.append(f"## {head}\n" + "\n".join(f"- {i}" for i in items))
    return "\n\n".join(out)


def _new_run_id(library: Path, card_id: str) -> str:
    slug = card_id.split("/")[-1]
    stem = f"{dt.date.today().isoformat()}-{slug}"
    n = 1
    while (library / "evals" / "runs" / f"{stem}-{n}").exists():
        n += 1
    return f"{stem}-{n}"


def prepare(library: Path, card_id: str, set_type: str, baseline: str = "none",
            run_id: str | None = None, words: str = "600-800") -> Path:
    library = Path(library)
    card = parse_card(library / "cards" / f"{card_id}.md")
    base = None if baseline == "none" else parse_card(library / "cards" / f"{baseline}.md")
    requests = read_set(library, set_type)
    run = library / "evals" / "runs" / (run_id or _new_run_id(library, card_id))
    rules = SCENE_RULES.format(words=words)
    for req, request in requests.items():
        (run / req).mkdir(parents=True, exist_ok=True)
        situation = f"Scene type: {set_type}\n{request}"
        a = f"# Request\n{situation}\n\n# How to write it\n{rules}\n\n# Pattern card\n{card_text(card)}\n"
        if base is None:
            b = f"# Request\n{situation}\n\n# How to write it\n{rules}\n"
        else:
            b = f"# Request\n{situation}\n\n# How to write it\n{rules}\n\n# Pattern card\n{card_text(base)}\n"
        (run / req / "A.prompt.md").write_text(a, encoding="utf-8")
        (run / req / "B.prompt.md").write_text(b, encoding="utf-8")
    meta = {"card": card_id, "baseline": baseline, "set": set_type, "words": words,
            "requests": list(requests)}
    (run / "run.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return run


# ---------------------------------------------------------------- judging

def checklist(card: Card) -> list[str]:
    turn = card.layers.get("turn", [""])[0]
    qs = [f"Is the turn reached: {turn}, and not undone?"]
    qs += [f"Is this rule kept: {rule}?" for rule in hard_rules(card)]
    qs.append("Does the scene escalate step by step?")
    return qs


def _meta(run: Path) -> dict:
    return json.loads((run / "run.json").read_text(encoding="utf-8"))


def judge_prompt(run: Path, library: Path) -> list[str]:
    meta = _meta(run)
    card = parse_card(library / "cards" / f"{meta['card']}.md")
    qs = "\n".join(f"- {q}" for q in checklist(card))
    missing = []
    for req in meta["requests"]:
        a, b = run / req / "A.md", run / req / "B.md"
        if not (a.is_file() and b.is_file()):
            missing.append(req)
            continue
        sa, sb = a.read_text(encoding="utf-8"), b.read_text(encoding="utf-8")
        for order, (x, y) in ((1, (sa, sb)), (2, (sb, sa))):
            text = f"{JUDGE_SYSTEM}\n\n# Checklist\n{qs}\n\n# Scene X\n{x}\n\n# Scene Y\n{y}\n"
            (run / req / f"judge.{order}.md").write_text(text, encoding="utf-8")
    return missing


def parse_reply(raw: str) -> dict | None:
    m = re.search(r"\{.*\}", raw or "", re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or data.get("winner") not in ("X", "Y", "tie"):
        return None
    return data


def judge_stem(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")


def store(run: Path, req: str, judge: str, order: int, raw: str) -> None:
    out = {"raw": raw, "parsed": parse_reply(raw)}
    (run / req / f"{judge_stem(judge)}.{order}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


def call(model: str, key: str, system: str, user: str, retries: int = 3) -> str:
    payload = {"model": model, "temperature": 0,
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(API, data=json.dumps(payload).encode(), method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "X-Title": "novel evals"})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=900) as resp:
                data = json.load(resp)
            if "error" in data:
                raise RuntimeError(json.dumps(data["error"], ensure_ascii=False))
            return data["choices"][0]["message"]["content"] or ""
        except urllib.error.HTTPError as e:
            if e.code in TRANSIENT and attempt < retries:
                time.sleep(10 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}") from None
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < retries:
                time.sleep(10 * (attempt + 1))
                continue
            raise RuntimeError(f"network: {e}") from None
    raise RuntimeError("unreachable")


def configured_judges(library: Path) -> list[str]:
    path = library / "evals" / "config.md"
    if not path.is_file():
        return [CLAUDE]
    meta, _ = read_frontmatter(path.read_text(encoding="utf-8"))
    judges = meta.get("judges", [CLAUDE])
    return judges if isinstance(judges, list) else [judges]


def resolve_pair(r1: dict | None, r2: dict | None) -> str:
    """Order 1 shows X=A, Y=B; order 2 shows X=B, Y=A. Map both back to A/B."""
    if not r1 or not r2 or r1.get("winner") not in ("X", "Y", "tie") or r2.get("winner") not in ("X", "Y", "tie"):
        return "error"
    p1 = {"X": "A", "Y": "B", "tie": "tie"}[r1["winner"]]
    p2 = {"X": "B", "Y": "A", "tie": "tie"}[r2["winner"]]
    return p1 if p1 == p2 and p1 != "tie" else "tie"


def picks(run: Path, req: str) -> dict[str, str]:
    """{judge: A|B|tie|error} for one request, from the stored replies."""
    out = {}
    for f in sorted((run / req).glob("*.1.json")):
        judge = f.name[: -len(".1.json")]
        r1 = json.loads(f.read_text(encoding="utf-8")).get("parsed")
        f2 = run / req / f"{judge}.2.json"
        r2 = json.loads(f2.read_text(encoding="utf-8")).get("parsed") if f2.is_file() else None
        out[judge] = resolve_pair(r1, r2)
    return out


def closeness(p: dict[str, str]) -> int:
    """0 = judges disagree, 1 = all tie or nothing known, 2 = unanimous."""
    known = {v for v in p.values() if v != "error"}
    if len(known) > 1:
        return 0
    if not known or known == {"tie"}:
        return 1
    return 2


def tally(run: Path, show: int = 3) -> list[str]:
    meta = _meta(run)
    rows, ranked = [], []
    for i, req in enumerate(meta["requests"]):
        p = picks(run, req)
        rows.append(f"| {req} | " + ", ".join(f"{j}: {v}" for j, v in p.items()) + " |")
        ranked.append((closeness(p), i, req))
    chosen = [req for _, _, req in sorted(ranked)[:show]]
    (run / "tally.md").write_text(
        "# Tally\n\n| Request | Judges (A = card, B = baseline) |\n|---|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8")
    sets = read_set(run.parents[2], meta["set"]) if (run.parents[2] / "evals").is_dir() else {}
    key, blind = {}, ["# Слепое сравнение", "",
                      "Для каждой пары: какая сцена лучше — 1, 2 или ничья?", ""]
    for n, req in enumerate(chosen, 1):
        order = ["A", "B"]
        random.Random(f"{run.name}/{req}").shuffle(order)
        key[req] = {"1": order[0], "2": order[1]}
        blind += [f"## Пара {n} ({req})", "", sets.get(req, ""), ""]
        for label, variant in (("1", order[0]), ("2", order[1])):
            blind += [f"### {label}", "", (run / req / f"{variant}.md").read_text(encoding="utf-8").strip(), ""]
    (run / "blind.md").write_text("\n".join(blind).rstrip() + "\n", encoding="utf-8")
    (run / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    return chosen


# ---------------------------------------------------------------- verdicts

def verdict(run: Path, library: Path, req: str, pick: str, note: str = "") -> dict:
    key = json.loads((run / "key.json").read_text(encoding="utf-8"))
    author = "tie" if pick == "tie" else key[req][pick]
    meta = _meta(run)
    row = {"date": dt.date.today().isoformat(), "run": run.name, "card": meta["card"],
           "baseline": meta["baseline"], "req": req, "author": author,
           "judges": picks(run, req), "note": note}
    log = library / "evals" / "log.jsonl"
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def report(library: Path, card: str | None = None) -> str:
    log = library / "evals" / "log.jsonl"
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()] if log.is_file() else []
    if card:
        rows = [r for r in rows if r.get("card") == card]
    lines = []
    for cid in sorted({r["card"] for r in rows}):
        rs = [r for r in rows if r["card"] == cid]
        won = sum(r["author"] == "A" for r in rs)
        lost = sum(r["author"] == "B" for r in rs)
        lines.append(f"{cid}: A won {won}, lost {lost}, tied {len(rs) - won - lost}")
    agree: dict[str, list[int]] = {}
    for r in rows:
        for judge, p in r.get("judges", {}).items():
            if p == "error":
                continue
            a = agree.setdefault(judge, [0, 0])
            a[0] += p == r["author"]
            a[1] += 1
    if agree:
        lines.append("Judge agreement with the author:")
        for judge, (ok, n) in sorted(agree.items()):
            lines.append(f"  {judge}: {ok}/{n} ({round(100 * ok / n)}%)")
    return "\n".join(lines) if lines else "no verdicts logged"


# ---------------------------------------------------------------- CLI

def _run_dir(arg: str, library: Path) -> Path:
    p = Path(arg)
    return p if p.is_dir() else library / "evals" / "runs" / arg


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="evals.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--card", required=True)
    p.add_argument("--set", required=True, dest="set_type")
    p.add_argument("--baseline", default="none")
    p.add_argument("--words", default="600-800", help="scene length, e.g. 1200-1500")
    for name in ("judge-prompt", "judge", "tally", "verdict", "add"):
        sub.add_parser(name).add_argument("run")
    sub.choices["judge"].add_argument("--judge", nargs="+")
    sub.choices["tally"].add_argument("--show", type=int, default=3)
    v = sub.choices["verdict"]
    v.add_argument("--req", required=True)
    v.add_argument("--pick", required=True, choices=["1", "2", "tie"])
    v.add_argument("--note", default="")
    ad = sub.choices["add"]
    ad.add_argument("--judge", default=CLAUDE)
    ad.add_argument("--req", required=True)
    ad.add_argument("--order", type=int, choices=[1, 2], required=True)
    ad.add_argument("--reply", type=Path, required=True)
    sub.add_parser("report").add_argument("--card")
    for name in sub.choices:
        sub.choices[name].add_argument("--library")
    a = ap.parse_args(argv)

    try:
        library = resolve_library(a.library, Path.cwd(), os.environ)
    except LibraryNotFound as e:
        print(e, file=sys.stderr)
        return 2

    if a.cmd == "prepare":
        run = prepare(library, a.card, a.set_type, a.baseline, words=a.words)
        print(run)
        return 0
    if a.cmd == "report":
        print(report(library, a.card))
        return 0

    run = _run_dir(a.run, library)
    if not (run / "run.json").is_file():
        print(f"not a run: {run}", file=sys.stderr)
        return 2
    if a.cmd == "judge-prompt":
        missing = judge_prompt(run, library)
        if missing:
            print("scenes missing for: " + ", ".join(missing))
            return 1
        print(f"judge prompts written in {run}")
        return 0
    if a.cmd == "add":
        store(run, a.req, a.judge, a.order, a.reply.read_text(encoding="utf-8"))
        print(f"stored {judge_stem(a.judge)}.{a.order}.json for {a.req}")
        return 0
    if a.cmd == "judge":
        models = a.judge or [j for j in configured_judges(library) if j != CLAUDE]
        if not models:
            print("no OpenRouter judges configured in evals/config.md")
            return 0
        load_env(Path.cwd() / ".env")
        key = os.environ.get(KEY)
        if not key:
            print(f"{KEY} is not set (shell or .env, CONVENTIONS.md §11); OpenRouter judges skipped")
            return 0
        failed = 0
        for req in _meta(run)["requests"]:
            for order in (1, 2):
                prompt = run / req / f"judge.{order}.md"
                if not prompt.is_file():
                    print(f"missing {prompt}; run judge-prompt first", file=sys.stderr)
                    return 2
                for model in models:
                    try:
                        store(run, req, model, order, call(model, key, "", prompt.read_text(encoding="utf-8")))
                    except RuntimeError as e:
                        failed += 1
                        print(f"{model} {req}.{order}: {e}", file=sys.stderr)
        print(f"judged {len(_meta(run)['requests'])} requests x 2 orders x {len(models)} judges")
        return 1 if failed else 0
    if a.cmd == "tally":
        chosen = tally(run, a.show)
        print("for the author: " + ", ".join(chosen))
        return 0
    if a.cmd == "verdict":
        row = verdict(run, library, a.req, a.pick, a.note)
        print(f"logged {row['req']}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
