#!/usr/bin/env python3
"""Chapter pictures: check a prompt, generate it, put the picture into the chapter — standard library only.

    image.py models                                                     # limits of the known models
    image.py check    FILE --model ID [--block L] [--sheet SHEET.md ...]
    image.py generate FILE --model ID [ID ...] --out DIR [--name ch05-r1] [--block L] [--ref PNG ...] [--dry-run]
    image.py place    --chapter N --image PNG --anchor "exact quote" [--caption TEXT] [--book N]
    image.py clean    --chapter N [--book N]                            # delete the rounds of a placed picture

Prompts live in Markdown files as ```prompt blocks, approved looks as ```locked-full and ```locked-short
blocks. `check` measures the prompt and finds each sheet's block in it word for word: a paraphrased face is
another face. In a `picture_look: film` series it also names words that give a drawing. `generate` spends the author's money on OpenRouter (OPENROUTER_API_KEY, CONVENTIONS §11).
Exit 0 = fine, 1 = findings or a failed request, 2 = refused or cannot run. Run from the series root.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter import BREAK_RE, FRONTMATTER_RE, IMAGE_RE, plain  # noqa: E402
from envfile import load_env  # noqa: E402
from plan import PlanError, read_series  # noqa: E402
from release import Book, queued  # noqa: E402

API = "https://openrouter.ai/api/v1/images"
TRANSIENT = {429, 500, 502, 503, 504, 520, 522, 524}  # pass on a plain retry, and are not billed

# id prefix: (hard limit, its unit, words after which details get lost, reference images, name).
# Collected 2026-09-21 from vendor pages; the word counts are our judgement.
# Nano Banana 3, FLUX 3, Muse, MAI and Seedream 5.5 added 2026-12-28. Longest prefix wins.
MODELS = {
    "google/gemini-2.5-flash-image": (32768, "tokens", 300, 3, "Nano Banana"),
    "google/gemini-3-pro-image": (65536, "tokens", 500, 14, "Nano Banana Pro"),
    "google/gemini-nano-banana-3": (131072, "tokens", 500, 14, "Nano Banana 3"),
    "google/gemini-3.1-flash-image": (65536, "tokens", 500, 14, "Nano Banana 2"),
    "openai/gpt-image": (32000, "chars", 500, 16, "GPT Image"),
    "black-forest-labs/flux.2": (32000, "tokens", 250, 8, "FLUX.2"),
    "black-forest-labs/flux-3": (32000, "tokens", 250, 10, "FLUX 3"),  # no published limit: FLUX.2's
    "meta/muse-image": (32000, "tokens", 300, 10, "Muse Image"),  # no published limit: a guess
    "microsoft/mai-image": (32000, "tokens", 300, 5, "MAI Image"),  # no published limit: a guess
    "bytedance-seed/seedream-5-5": (600, "words", 300, 10, "Seedream 5.5"),
    "bytedance-seed/seedream": (600, "words", 300, 14, "Seedream"),
    "qwen/qwen-image": (800, "chars", 120, 4, "Qwen-Image"),
    "recraft/recraft-v3": (1000, "chars", 150, 1, "Recraft V3"),
    "recraft/recraft-v4": (10000, "chars", 300, 1, "Recraft V4"),
}
# Words that turn a photograph into a drawing or a render. Only in what the prompt asks for, not in `AVOID:`.
DRAWN = re.compile(r"\b(anime|manga|cartoon|comic[- ]book|illustrat\w*|cel[- ]shad\w*|concept art|digital (?:art|painting)"
                   r"|watercolou?r|line ?art|unreal engine|octane|3d render\w*|masterpiece|8k)\b", re.I)
FENCE = re.compile(r"^```([\w-]+)[ \t]*([^\n]*)\n(.*?)^```[ \t]*$", re.M | re.S)


def fenced(path: Path, kind: str) -> list[tuple[str, str]]:
    """(label, body) of every ```kind block."""
    if not path.is_file():
        raise PlanError(f"no such file: {path}")
    return [(label.strip(), body.strip()) for k, label, body in FENCE.findall(path.read_text(encoding="utf-8")) if k == kind]


def prompt_of(path: Path, wanted: str) -> str:
    """A prompt by its label (```prompt 2c) or its position. A label survives blocks added above it."""
    found = fenced(path, "prompt")
    hits = [body for label, body in found if label == wanted]
    if not hits and wanted.isdigit() and 1 <= int(wanted) <= len(found):
        hits = [found[int(wanted) - 1][1]]
    if len(hits) != 1:
        raise PlanError(f"{path}: {len(hits)} prompt blocks '{wanted}' of {len(found)} "
                        f"(labels: {', '.join(label for label, _ in found if label) or 'none'})")
    return hits[0]


def cmd_models(_) -> int:
    for prefix, (hard, unit, soft, refs, name) in MODELS.items():
        print(f"{prefix:32} {name:16} limit {hard} {unit}, best under {soft} words, {refs} reference images")
    return 0


def cmd_check(a) -> int:
    known = [p for p in MODELS if a.model.startswith(p)]
    if not known:
        raise PlanError(f"'{a.model}' is not in the table: read the vendor's limit, then add it to image.py")
    hard, unit, soft, refs, _ = MODELS[max(known, key=len)]
    text = prompt_of(a.file, a.block)
    words = len(text.split())
    # About 4 characters a token in English, 2.5 in Cyrillic.
    size = {"chars": len(text), "words": words,
            "tokens": round(len(text) / (4 if sum(map(str.isascii, text)) > 0.9 * len(text) else 2.5))}[unit]
    problems = []
    if size > hard:
        problems.append(f"over the limit  {size} {unit}, {a.model} takes {hard}")
    elif words > soft:
        problems.append(f"long  {words} words; past {soft} this model starts to lose details")
    labels = sorted(set(map(int, re.findall(r"\bImage (\d+)\b", text))))
    if labels and labels != list(range(1, len(labels) + 1)):
        problems.append(f"references  labels {labels} do not run from 1 without gaps")
    if len(labels) > refs:
        problems.append(f"references  {len(labels)} labelled, the model takes {refs}")
    look = read_series(Path(".")).get("picture_look") if Path("SERIES.md").is_file() else None
    if look == "film" and not text.startswith("Edit "):
        asked = re.sub(r"^AVOID:.*?(?=^[A-Z]+:|\Z)", "", text, flags=re.M | re.S)
        drawn = sorted({w.lower() for w in DRAWN.findall(asked)})
        if drawn:
            problems.append(f"not a film  {', '.join(drawn)}: these words give a drawing or a render (film.md)")
        if not re.search(r"photo|live-action", asked, re.I):
            problems.append("not a film  the prompt never says it is a photograph or a live-action still (film.md)")
    flat = " ".join(text.split())
    for sheet in a.sheet:
        blocks = {k: [" ".join(b.split()) for _, b in fenced(sheet, k)] for k in ("locked-full", "locked-short")}
        used = next((k for k, bodies in blocks.items() if any(b and b in flat for b in bodies)), None)
        if used:
            print(f"{sheet.name}: {used}, word for word")
        else:
            problems.append(f"changed  no locked block of {sheet} stands in the prompt word for word")
    for p in problems:
        print(p)
    print(f"words={words} {unit}={size}/{hard} references={len(labels)}/{refs} problems={len(problems)}")
    return 1 if problems else 0


def data_url(path: Path) -> str:
    return f"data:{mimetypes.guess_type(path)[0] or 'image/png'};base64,{base64.b64encode(path.read_bytes()).decode()}"


def request(body: dict, key: str, retries: int = 2) -> dict:
    req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            error, again = f"HTTP {e.code} {e.read().decode(errors='replace')[:800]}", e.code in TRANSIENT
        except (urllib.error.URLError, TimeoutError) as e:
            # The request may have been taken and billed: do not send it twice.
            error, again = str(getattr(e, "reason", e)), False
        if not again or attempt == retries:
            raise PlanError(error)
        print(f"retry in {20 * 2 ** attempt}s: {error[:120]}", file=sys.stderr)
        time.sleep(20 * 2 ** attempt)
    raise AssertionError


def cmd_generate(a) -> int:
    text = prompt_of(a.file, a.block)
    for ref in a.ref:
        if not ref.is_file():
            raise PlanError(f"no such reference image: {ref}")
    labels = set(re.findall(r"\bImage (\d+)\b", text))
    if len(labels) != len(a.ref):
        raise PlanError(f"the prompt names {len(labels)} images, --ref gives {len(a.ref)}")
    if a.name and len(a.model) > 1:
        raise PlanError("--name is for one model; several are saved under their own names")
    names = {m: a.name or m.replace("/", "_") for m in a.model}
    taken = [str(p) for n in names.values() for p in a.out.glob(f"{n}.*")]
    if taken:
        raise PlanError(f"{', '.join(taken)} exists: a new round gets a new --name")
    load_env()
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key and not a.dry_run:
        raise PlanError("OPENROUTER_API_KEY is not set in the shell or in ./.env (CONVENTIONS §11)")
    failed = 0
    for model in a.model:
        body = {"model": model, "prompt": text, "aspect_ratio": a.aspect_ratio, "resolution": a.resolution}
        if a.seed is not None:
            body["seed"] = a.seed
        if a.quality:
            body["quality"] = a.quality
        if a.dry_run:
            print(json.dumps({**body, "input_references": [str(r) for r in a.ref]}, ensure_ascii=False, indent=1))
            continue
        if a.ref:
            body["input_references"] = [{"type": "image_url", "image_url": {"url": data_url(r)}} for r in a.ref]
        try:
            result = request(body, key)
            item = (result.get("data") or [{}])[0]
            if not item.get("b64_json"):
                raise PlanError(f"no image in the answer: {json.dumps(result)[:800]}")
        except PlanError as e:
            print(f"FAILED {model}: {e}")
            failed += 1
            continue
        kind = (item.get("media_type") or "image/png").split("/")[-1].replace("jpeg", "jpg")
        a.out.mkdir(parents=True, exist_ok=True)
        dest = a.out / f"{names[model]}.{kind}"
        dest.write_bytes(base64.b64decode(item["b64_json"]))
        cost = (result.get("usage") or {}).get("cost")
        print(f"{dest} {dest.stat().st_size // 1024} KB" + (f" ${cost}" if cost is not None else ""))
    return 1 if failed else 0


def target_of(draft: Path, src: str) -> Path:
    return Path(os.path.normpath(draft.resolve().parent / src))


def cmd_place(a) -> int:
    b = Book(a.book)
    draft = b.text(b.home_lang, a.chapter)
    image = Path(os.path.normpath(a.image.resolve()))
    if not image.is_file():
        raise PlanError(f"no such image: {a.image}")
    rows = [(lang, b.last(lang, a.chapter)) for lang in b.langs]
    live = [lang for lang, row in rows if row and not queued(row)]
    if live:
        raise PlanError(f"chapter {a.chapter} is live ({', '.join(live)}): readers have its text (CONVENTIONS §15)")
    text = draft.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    head, body = (text[:m.end()], text[m.end():]) if m else ("", text)

    # An earlier version of this picture goes; approving again moves it and never doubles it.
    def other(match: re.Match) -> str:
        return "" if target_of(draft, match[1]).with_suffix("") == image.with_suffix("") else match[0]
    body = re.sub(r"\n\n!\[[^\]\n]*\]\(([^)\n]*)\)[ \t]*(?=\n|\Z)", other, body)

    needle = plain(a.anchor).strip("«»\"“” ")
    if not needle:
        raise PlanError("the anchor is empty")
    paras = [p for p in re.finditer(r"[^\n]+(?:\n(?![ \t]*\n)[^\n]+)*", body)
             if not p[0].startswith("#") and not IMAGE_RE.match(p[0]) and not BREAK_RE.match(p[0].strip())]
    count = sum(plain(p[0]).count(needle) for p in paras)
    if count != 1:
        raise PlanError(f"the anchor stands in {draft.name} {count} times, not once; nothing written: «{needle}»")
    para = next(p for p in paras if needle in plain(p[0]))
    link = Path(os.path.relpath(image, draft.resolve().parent)).as_posix()
    caption = re.sub(r"[\[\]\n]", " ", a.caption).strip()
    new = f"{head}{body[:para.end()]}\n\n![{caption}]({link}){body[para.end():]}"
    if new != text:
        draft.write_text(new, encoding="utf-8")
    line = new[: new.index(f"]({link})")].count("\n") + 1
    print(f"{'placed' if new != text else 'unchanged'} {link} at {draft.name}:{line}")
    behind = [lang for lang in b.langs if lang != b.home_lang and b.text(lang, a.chapter).is_file()]
    if new != text and behind:
        print(f"note: the editions are behind now: {', '.join(behind)} (localize)")
    if any(row for _, row in rows):
        print("note: the chapter is on a timer: it must be uploaded again (publish)")
    return 0


def cmd_clean(a) -> int:
    b = Book(a.book)
    draft = b.text(b.home_lang, a.chapter)
    folder = b.root / "illustration/images" / b.dir.name
    links = re.findall(r"^!\[[^\]\n]*\]\(([^)\n]*)\)", draft.read_text(encoding="utf-8"), re.M)
    placed = {target_of(draft, src) for src in links}
    if not any(p.parent == folder.resolve() and p.stem == f"ch{a.chapter:02d}" and p.is_file() for p in placed):
        raise PlanError(f"chapter {a.chapter} has no approved picture in its text yet; the rounds stay")
    rounds = [p for p in sorted(folder.glob(f"ch{a.chapter:02d}-*")) if p.resolve() not in placed
              and re.fullmatch(rf"ch{a.chapter:02d}-r\d+\.(png|jpg|webp)", p.name)]
    for p in rounds:
        p.unlink()
        print(f"deleted {p.name}")
    print(f"deleted={len(rounds)}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models").set_defaults(run=cmd_models)
    c, g = sub.add_parser("check"), sub.add_parser("generate")
    for p in (c, g):
        p.add_argument("file", type=Path)
        p.add_argument("--block", default="1", help="the block's label, or its position")
    c.add_argument("--model", required=True)
    c.add_argument("--sheet", nargs="*", type=Path, default=[], help="every sheet this prompt uses")
    c.set_defaults(run=cmd_check)
    g.add_argument("--model", nargs="+", required=True)
    g.add_argument("--out", type=Path, required=True)
    g.add_argument("--name")
    g.add_argument("--ref", nargs="*", type=Path, default=[], help="in the order of the Image N labels")
    g.add_argument("--aspect-ratio", default="3:2")
    g.add_argument("--resolution", default="1K")
    g.add_argument("--quality", help="only for a model that lists it: low, medium, high, max (the price follows)")
    g.add_argument("--seed", type=int, help="only for a model that lists it")
    g.add_argument("--dry-run", action="store_true")
    g.set_defaults(run=cmd_generate)
    p = sub.add_parser("place")
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--anchor", required=True)
    p.add_argument("--caption", default="")
    p.set_defaults(run=cmd_place)
    k = sub.add_parser("clean")
    k.set_defaults(run=cmd_clean)
    for q in (p, k):
        q.add_argument("--chapter", type=int, required=True)
        q.add_argument("--book", type=int)
    a = ap.parse_args(argv)
    try:
        return a.run(a)
    except PlanError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
