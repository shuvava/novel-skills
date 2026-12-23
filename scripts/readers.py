#!/usr/bin/env python3
"""Fresh-context readers of a chapter plan or a draft — standard library only.

    readers.py prompt TARGET --check breaks|facts|cold|prose|voice|native --dir D  # D/<check>.prompt.md
    readers.py run    TARGET --check prose --dir D [--model ID ...]            # outside models (OpenRouter)
    readers.py add    TARGET --check C --dir D --reply R.json [--reply R2.json]  # D/<check>.report.md
    readers.py apply  TARGET --check C --dir D --take 1,3 | --all [--skip 2]   # make the accepted fixes

A reader gets the prompt file as its whole task and nothing of the drafting conversation: whoever shares
the drafter's context shares its blind spots. It answers in JSON. `add` keeps a flag only when its quote is
exactly in the target, merges flags on the same sentence, and lists them in the order of the text.
Run from the series root (CONVENTIONS.md §8).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evals import KEY, call, judge_stem  # noqa: E402
from envfile import load_env  # noqa: E402
from patterns import _strip_frontmatter  # noqa: E402
from plan import PlanError, read_series  # noqa: E402

SHAPE = """
Answer with one JSON object only, nothing before or after:
{"notes": [%s],
 "flags": [{"quote": "<3-25 words copied exactly from the target>",
   "problem": "<one or two plain lines, in the target's language>",
   "evidence": "<file and the words it holds, or empty>",
   "fix": "<replacement for the quote, or empty>"}]}
A quote must match the target character for character and be long enough to occur only once."""

LOOKUP = """Facts are in `bible/` (not `bible/drafted/`, which is unreviewed), in `series/continuity.md` and in
the earlier chapters under `books/*/drafts/`. Look things up before you judge."""

TASKS = {
    "breaks": f"""You are a reader who keeps asking "why?". The target is the plan of a chapter, or a draft of it.
You do not judge style, or whether people chose well. You look for places where the story's logic breaks.
{LOOKUP}

1. For everyone who acts, open their page in `bible/characters/` and note how they act and what they
   would never do.
2. List every event in order: each action, decision, refusal, silence, and each thing someone
   conspicuously does not do.
3. For each, find the cause: on the page, in an earlier chapter, or in the person's own aims. "The plot needs
   it" is not a cause. A cause marked «за кадром» or "offstage" is a cause; do not ask about it unless
   someone states it who could not know it.
4. For each, find what it contradicts: what the person said or feared earlier, who they are, the obvious
   means at hand that they ignore.
5. Flag an event with no cause, one that contradicts something, and an important decision that happens
   where the reader cannot see it. A joke about a contradiction does not remove it.

At most 12 flags. Write `problem` as the question a reader asks aloud: «почему он…, если…?». Leave `fix` empty.
""" + SHAPE % '"<event: its cause, one line each>"',
    "facts": f"""You check one drafted chapter against what this story has established. You are not an editor of style.
{LOOKUP}

Flag:
- a fact, date, place, distance, name or age that disagrees with the bible or an earlier chapter;
- a power used without its recorded cost or past its limit;
- someone who knows what they had no way to learn;
- someone doing what their page says they would never do;
- an object, wound or person that is not where the text left it;
- a specific detail later chapters would lean on that no file gives: say "new".

Put the file and its exact words in `evidence`. Something supported is not a flag. At most 15 flags.
""" + SHAPE % '"<new fact the chapter establishes, one line each>"',
    "cold": """You picked up a serial and are reading this chapter for pleasure. You know only what is on the page. Open no
other file. Be honest: the author wants to know where the book is boring, and politeness is useless.

In `notes`, answer for each scene in order, one string per question, with the scene's first words:
- what changed by the end of it, in one line;
- what each person in it wants, as far as you can tell;
- whether you noticed attraction between anyone, and which words showed it;
- where you smiled, if you did;
- in a fight or a danger: could you follow who did what, and what was at risk besides a life;
- where you would start to skim.
Last note: would you open the next chapter, and what for?

In `flags`, put the places where you were bored, lost, or did not believe it. At most 10. Leave `fix` empty.
""" + SHAPE % '"<answer>"',
    "prose": """You are a strict native reader of fiction in the target's language. Point at what a reader stumbles on:
- a broken collocation or idiom, wrong agreement or government, a sentence whose end lost its start;
- an image that does not form a picture; an abstraction where a person would name a thing;
- a sentence that has to be read twice, or that nobody would write or say;
- a world word with no gloss at its first use in the chapter; a line so clipped that the listener could
  not know their part; a price without what it is for;
- a joke that does not land: solved like a puzzle, explained, or built on a phrase that is not idiomatic;
- a claim the next line undoes, a count that does not add up;
- a habit of machine prose repeated across the chapter: the same sentence shape, "not X but Y", triplets,
  a moral at the end of a scene.

Do not flag the narrator's deliberate pomposity or slang, a character's way of speaking, or word order you
would merely prefer. The notes after the text hold the book's own style and the author's verdicts: they
outrank your taste.
`fix`: the smallest repair, same facts, same action, same joke. A different verb is a different fact: when
you cannot fix it without changing the meaning, leave `fix` empty. A garbled proverb gets its real form back.
At most 20 flags; ten precise ones beat forty doubtful.
""" + SHAPE % '',
    "voice": """You check only how each line of dialogue sounds in its speaker's mouth.
For every speaker open their page in `bible/characters/`: the `Voice` section, its sample lines and `Would
never say`. The narrator of a first-person book has a page too. Check every spoken line: words, address,
sentence length, habits (at most three per person per chapter), and whether another person in the scene could
have said it. A rule that depends on company or place: check who is present first.

`fix` replaces the quote: the smallest change that makes it theirs. Keep what the line says and does, its
joke and its punctuation. Put the broken rule in `evidence`, copied from the page.
""" + SHAPE % '"<speaker: page, or none; lines checked>"',
    "native": """You read serial fiction in the target's language every day, and this is your native market. You have not been
told where the text comes from. Open no other file. Point at what betrays a translation or stops you:
- a sentence built the way another language builds it; an idiom nobody here says; a false friend;
- dialogue punctuation, address or titles that are not how fiction here does it;
- a name, dish, joke or reference that needs a culture you do not have, where the story needs you to get it;
- a line meant to be funny, frightening or tender that is only correct;
- a term a reader of this genre here would expect under another name.

Do not flag invented words of this world, a character's own way of speaking, or anything the notes after the
text settle: they outrank your taste. `fix`: the smallest repair with the same facts. At most 20 flags.
In `notes`: would you guess it was translated, and from which sentence; where you smiled; whether you would
open the next chapter.
""" + SHAPE % '"<answer>"',
    "same": """You get an original and the same paragraphs of a localized edition, said back by someone who never saw the
original. Find what the edition changed. Open no other file.

Must be the same: events and their order, who does and says what, who knows what, numbers that matter, the
rules of magic and their price, ages, how people stand to each other, what is only hinted, the point of a
joke. May differ: wording, sayings, names and skin listed under "Allowed changes", units, word order.
A difference that saying it back could cause by itself is not a flag, unless the meaning turned over.

`quote`: the words of the ORIGINAL whose meaning was lost, added to or changed. `evidence`: the paragraph
number and the words said back. Leave `fix` empty.
""" + SHAPE % '',
}


def body(path: Path) -> str:
    text = _strip_frontmatter(path.read_text(encoding="utf-8"))
    return "\n".join(line for line in text.splitlines() if not line.startswith("![")).strip()


def section_of(path: Path, heading: str) -> str:
    if not path.is_file():
        return ""
    m = re.search(rf"(?ms)^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"))
    return m[1].strip() if m else ""


def harness(target: Path) -> Path:
    """The HARNESS.md of the book the target belongs to."""
    parts = target.resolve().parts
    if "books" in parts:
        i = len(parts) - 1 - parts[::-1].index("books")
        return Path(*parts[: i + 2]) / "plan/HARNESS.md"
    return Path("plan/HARNESS.md")


def build_prompt(target: Path, check: str) -> str:
    if check == "same":
        raise PlanError("`edition.py same` writes this prompt: it needs the edition said back")
    extra = ""
    if check == "native":
        sheet = target.parent.parent / "SHEET.md"
        extra = f"\n\n---\n\n# NOTES\n\n{body(sheet)}" if sheet.is_file() else ""
    if check == "prose":
        style = Path("bible/style.md")
        notes = [body(style) if style.is_file() else "",
                 section_of(harness(target), "Naturalness examples"), section_of(harness(target), "Overused patterns")]
        extra = "\n\n---\n\n# NOTES\n\n" + "\n\n".join(n for n in notes if n) if any(notes) else ""
    if check == "breaks":
        asked = section_of(harness(target), "Logic examples")
        extra = f"\n\n---\n\n# Questions this author asked before; ask questions like these\n\n{asked}" if asked else ""
    where = "" if check in ("cold", "native") else f": {target}"
    return f"{TASKS[check]}\n\n---\n\n# TARGET{where}\n\n{body(target)}{extra}\n"


def parse_reply(raw: str) -> tuple[list[str], list[dict]]:
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        raise ValueError("no JSON object in the reply")
    data = json.loads(m[0])
    if not isinstance(data, dict) or not isinstance(data.get("flags"), list):
        raise ValueError("the reply has no `flags` list")
    flags = [{k: str(f.get(k) or "") for k in ("quote", "problem", "evidence", "fix")}
             for f in data["flags"] if isinstance(f, dict) and f.get("quote")]
    return [str(n) for n in data.get("notes") or []], flags


def sentence_at(text: str, pos: int) -> int:
    """Start of the sentence that holds `pos`: flags in one sentence are one entry."""
    ends = [m.end() for m in re.finditer(r"[.!?…]+[»\"”)]*\s+|\n+", text[:pos])]
    return ends[-1] if ends else 0


def merge(text: str, replies: list[tuple[str, list[dict]]]) -> tuple[list[dict], list[str]]:
    entries: dict[int, dict] = {}
    dropped = []
    for reader, flags in replies:
        for f in flags:
            count = text.count(f["quote"])
            if count != 1:
                dropped.append(f"{reader}: «{f['quote']}» occurs {count} times")
                continue
            pos = text.index(f["quote"])
            entry = entries.setdefault(sentence_at(text, pos), {"pos": pos, "flags": []})
            entry["flags"].append({"reader": reader, **f})
    merged = [entries[k] for k in sorted(entries)]
    return [{"n": i, **e} for i, e in enumerate(merged, 1)], dropped


def cmd_prompt(a) -> int:
    a.dir.mkdir(parents=True, exist_ok=True)
    out = a.dir / f"{a.check}.prompt.md"
    out.write_text(build_prompt(a.target, a.check), encoding="utf-8")
    print(f"wrote {out}")
    return 0


def cmd_run(a) -> int:
    critics = read_series(Path.cwd()).get("critics") or []
    models = a.model or [c for c in ([critics] if isinstance(critics, str) else critics) if c != "claude"]
    if not models:
        print("no outside readers in `critics:`")
        return 0
    load_env()
    key = os.environ.get(KEY)
    if not key:
        print(f"skipped: {KEY} is not set")
        return 0
    a.dir.mkdir(parents=True, exist_ok=True)
    failed = False
    for model in models:
        try:
            reply = call(model, key, "Follow the task exactly.", build_prompt(a.target, a.check))
        except RuntimeError as e:
            print(f"{model}: {e}", file=sys.stderr)
            failed = True
            continue
        out = a.dir / f"{a.check}.{judge_stem(model)}.json"
        out.write_text(reply, encoding="utf-8")
        print(f"wrote {out}")
    return 1 if failed else 0


def cmd_add(a) -> int:
    text = body(a.target)
    replies, notes = [], []
    for path in a.reply:
        try:
            n, flags = parse_reply(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"unreadable reply {path}: {e}", file=sys.stderr)
            return 2
        replies.append((path.stem, flags))
        notes += [f"- {line}" for line in n]
    entries, dropped = merge(text, replies)
    (a.dir / f"{a.check}.flags.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"# {a.check}: {a.target}", ""]
    for e in entries:
        lines.append(f"## {e['n']}")
        for f in e["flags"]:
            lines += [f"- quote: «{f['quote']}»", f"  problem ({f['reader']}): {f['problem']}"]
            lines += [f"  evidence: {f['evidence']}"] if f["evidence"] else []
            lines += [f"  fix: «{f['fix']}»"] if f["fix"] else []
        lines.append("")
    if notes:
        lines += ["## Notes", *notes, ""]
    if dropped:
        lines += ["## Dropped: the quote is not in the text exactly once", *[f"- {d}" for d in dropped]]
    report = a.dir / f"{a.check}.report.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"flags={len(entries)} dropped={len(dropped)} report={report}")
    return 0


def numbers(raw: str | None) -> set[int]:
    try:
        return {int(x) for x in (raw or "").split(",") if x.strip()}
    except ValueError:
        raise PlanError(f"expected numbers like 1,3 — found '{raw}'") from None


def cmd_apply(a) -> int:
    if a.all == bool(a.take):
        raise PlanError("say which fixes: --take 1,3 or --all")
    path = a.dir / f"{a.check}.flags.json"
    if not path.is_file():
        raise PlanError(f"no {path}: run `add` first")
    entries = {e["n"]: e for e in json.loads(path.read_text(encoding="utf-8"))}
    wanted = (set(entries) if a.all else numbers(a.take)) - numbers(a.skip)
    unknown = wanted - set(entries)
    if unknown:
        raise PlanError(f"no such item: {', '.join(map(str, sorted(unknown)))}")
    text = a.target.read_text(encoding="utf-8")
    failed = 0
    for n in sorted(wanted):
        fix = next((f for f in entries[n]["flags"] if f["fix"] and f["fix"] != f["quote"]), None)
        if not fix or text.count(fix["quote"]) != 1:
            print(f"{n}: not applied — {'the text changed since `add`' if fix else 'no fix was given'}")
            failed += 1
            continue
        text = text.replace(fix["quote"], fix["fix"])
        print(f"{n}: «{fix['quote']}» → «{fix['fix']}»")
    a.target.write_text(text, encoding="utf-8")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, run in (("prompt", cmd_prompt), ("run", cmd_run), ("add", cmd_add), ("apply", cmd_apply)):
        p = sub.add_parser(name)
        p.add_argument("target", type=Path)
        p.add_argument("--check", choices=sorted(TASKS), required=True)
        p.add_argument("--dir", type=Path, required=True)
        p.set_defaults(run=run)
        if name == "run":
            p.add_argument("--model", action="append")
        if name == "add":
            p.add_argument("--reply", type=Path, action="append", required=True)
        if name == "apply":
            p.add_argument("--take")
            p.add_argument("--all", action="store_true")
            p.add_argument("--skip")
    args = ap.parse_args(argv)
    try:
        if not args.target.is_file():
            raise PlanError(f"no such file: {args.target}")
        return args.run(args)
    except PlanError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
