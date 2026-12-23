#!/usr/bin/env python3
"""Localized editions of a finished chapter — standard library only.

    edition.py prepare --lang en --chapter N [--book N] [--refreeze]   # freeze the source, print what to write
    edition.py terms   --lang en --chapter N [--book N]                # names and bible pages without a rendering
    edition.py check   --lang en --chapter N [--book N]                # alignment, leftovers, omissions, glossary
    edition.py stale   --lang en --chapter N [--book N]                # source paragraphs changed since
    edition.py status  [--book N]                                      # every chapter in every edition
    edition.py back    --lang en --chapter N --dir D [--blocks 1-9,14] # prompt: say it back in book_language
    edition.py same    --lang en --chapter N --dir D                   # prompt: compare that with the source

Source paragraph N is edition paragraph N. That one rule lets a script find a dropped paragraph, a
shortened one, a name rendered two ways and what to redo after the source changed.
`back` is for a reader who never sees the source; its answer goes to D/back.md, and `same` needs it.

Exit 0 = clean, 1 = findings, 2 = cannot run. Run from the series root (CONVENTIONS.md §8).
"""

from __future__ import annotations

import argparse
import difflib
import math
import re
import shutil
import statistics
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter import front_value, parse_chapter, plain  # noqa: E402
from draft import chapter_file  # noqa: E402
from patterns import read_frontmatter  # noqa: E402
from plan import PlanError, is_none, read_series, read_table, resolve_book  # noqa: E402
from readers import TASKS  # noqa: E402

LOW, HIGH, LONG = 0.6, 1.6, 80  # a paragraph's length ratio against the chapter's median; shortest one judged
GLOSSARY = """# Glossary — {lang}

One rendering per name, term, saying and variable element, for the whole series.

| source | match | target | avoid | kind | page | note |
|---|---|---|---|---|---|---|
"""


class Edition:
    def __init__(self, root: Path, lang: str, chapter: int, book: int | None):
        langs = editions(root)
        if lang not in langs:
            raise PlanError(f"'{lang}' is not in `editions:` of SERIES.md ({', '.join(langs) or 'none set'})")
        self.lang, self.home = lang, root / "editions" / lang
        bookdir = resolve_book(root, book)
        self.source = chapter_file(bookdir, chapter)
        self.path = self.home / bookdir.name / self.source.name
        self.frozen = self.home / bookdir.name / "source" / f"ch{chapter:02d}.md"

    def blocks(self, path: Path) -> list[tuple]:
        """Blocks as compared: plain text, no alt text. The frozen copy keeps the draft's image paths."""
        base = self.source.parent if path == self.frozen else None
        return [("p", plain(b[1])) if b[0] == "p" else b[:2] for b in parse_chapter(path, base)["blocks"]]

    def need(self, *paths: Path) -> None:
        for p in paths:
            if not p.is_file():
                raise PlanError(f"missing {p.relative_to(Path.cwd())}: run prepare, then write the edition")


def editions(root: Path) -> list[str]:
    value = read_series(root).get("editions") or []
    return [value] if isinstance(value, str) else list(value)


def cell(row: dict, key: str) -> list[str]:
    value = row.get(key, "")
    return [] if is_none(value) else [x.strip() for x in value.split(",") if x.strip()]


def glossary(home: Path) -> list[dict]:
    path = home / "GLOSSARY.md"
    return [r for r in read_table(path, ("match", "target")) if not is_none(r["target"])] if path.is_file() else []


def stem(pattern: str) -> re.Pattern:
    """`Анн*` matches every form that starts so; `Верн* щит*` matches a phrase that inflects in each word."""
    body = r"\w*".join(re.escape(part) for part in pattern.split("*"))
    return re.compile(rf"(?<!\w){body}(?!\w)", re.I)


def script_of(ch: str) -> str:
    return unicodedata.name(ch, "").split(" ")[0] if ch.isalpha() else ""


def main_script(text: str) -> str:
    seen = [s for s in map(script_of, text) if s]
    return statistics.mode(seen) if seen else ""


def shape(blocks: list[tuple]) -> list[str]:
    return [b[0] if b[0] != "image" else f"image {b[1]}" for b in blocks]


def show(block: tuple) -> str:
    return block[1] if len(block) > 1 else "* * *"


def unpaired(s: list[tuple], t: list[tuple]) -> tuple[list[int], list[int]]:
    """Blocks without a partner, guessed by kind and length: the cheapest way to walk both texts."""
    size = lambda blocks: sum(len(show(b)) for b in blocks) or 1  # noqa: E731
    scale, skip = size(t) / size(s), 0.7
    best = {(0, 0): (0.0, None)}
    for i in range(len(s) + 1):
        for j in range(len(t) + 1):
            ways = []
            if i:
                ways.append((best[i - 1, j][0] + skip, (i - 1, j)))
            if j:
                ways.append((best[i, j - 1][0] + skip, (i, j - 1)))
            if i and j and shape(s[i - 1: i]) == shape(t[j - 1: j]):
                ratio = (len(show(t[j - 1])) + 5) / (len(show(s[i - 1])) * scale + 5)
                ways.append((best[i - 1, j - 1][0] + abs(math.log(ratio)), (i - 1, j - 1)))
            if ways:
                best[i, j] = min(ways)
    lost, extra, at = [], [], (len(s), len(t))
    while best[at][1]:
        i, j = best[at][1]
        if at[1] == j:
            lost.append(i)
        elif at[0] == i:
            extra.append(j)
        at = (i, j)
    return lost[::-1], extra[::-1]


def cmd_prepare(e: Edition, a) -> int:
    status = front_value(parse_chapter(e.source)["front"], "status")
    if status != "final":
        raise PlanError(f"{e.source.name} is not final (status: {status or 'none'}): reconcile it first")
    if e.frozen.is_file() and e.path.is_file() and e.blocks(e.frozen) != e.blocks(e.source) and not a.refreeze:
        raise PlanError("the source changed since this edition was made: run `stale`, redo those paragraphs, "
                        "then prepare --refreeze")
    e.frozen.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(e.source, e.frozen)
    gloss = e.home / "GLOSSARY.md"
    if not gloss.exists():
        gloss.write_text(GLOSSARY.format(lang=e.lang), encoding="utf-8")
    blocks = e.blocks(e.frozen)
    print(f"source: {e.frozen.relative_to(Path.cwd())}")
    print(f"write:  {e.path.relative_to(Path.cwd())}{'  (exists)' if e.path.is_file() else ''}")
    print(f"blocks: {len(blocks)}, of them paragraphs {sum(b[0] == 'p' for b in blocks)}")
    for n, b in enumerate(blocks, 1):
        if b[0] == "image":
            up = "../" * (len(e.path.relative_to(Path.cwd()).parts) - 1)
            print(f"block {n}: ![<alt text, localized>]({up}{b[1]})")
    if not (e.home / "SHEET.md").is_file():
        print(f"missing: editions/{e.lang}/SHEET.md — settle the market's decisions before chapter 1")
        return 1
    return 0


def cmd_terms(e: Edition, a) -> int:
    rows = glossary(e.home)
    covered = {p for r in rows for p in cell(r, "page")}
    pages = []
    bible = Path.cwd() / "bible"
    for path in sorted(bible.rglob("*.md")):
        name = path.relative_to(bible).as_posix()
        if name.startswith("drafted/") or name == "style.md" or name in covered:
            continue
        meta, _ = read_frontmatter(path.read_text(encoding="utf-8"))
        if meta.get("localization") == "variable" or name.startswith("characters/"):
            pages.append(name)
    known = [stem(m) for r in rows for m in cell(r, "match")]
    found: dict[str, str] = {}
    for b in e.blocks(e.source):
        if b[0] != "p":
            continue
        for m in re.finditer(r"\w+(?:-\w+)*", b[1]):
            before = b[1][: m.start()].rstrip()
            if m[0][0].isupper() and len(m[0]) > 1 and before and before[-1] not in ".!?…:«\"„“—–-(" \
                    and not any(k.match(b[1], m.start()) for k in known):
                found.setdefault(m[0], b[1][max(0, m.start() - 40): m.end() + 40])
    for name in pages:
        print(f"page  bible/{name} has no glossary row")
    for word in sorted(found, key=str.lower):
        print(f"word  {word}: …{found[word]}…")
    print(f"pages={len(pages)} words={len(found)} glossary={len(rows)}")
    return 1 if pages or found else 0


def cmd_check(e: Edition, a) -> int:
    e.need(e.frozen, e.path)
    src, out = parse_chapter(e.frozen, e.source.parent), parse_chapter(e.path)
    s, t = e.blocks(e.frozen), e.blocks(e.path)
    errors, look = [], []
    if shape(s) != shape(t):
        lost, extra = unpaired(s, t)
        errors += [f"alignment  source {i + 1} has no partner, or was merged: «{show(s[i])[:60]}»" for i in lost]
        errors += [f"alignment  edition {j + 1} has no partner, or was split off: «{show(t[j])[:60]}»" for j in extra]
        errors.append(f"alignment  {len(s)} blocks in the source, {len(t)} in the edition; nothing else was checked")
        return report(errors, look)
    if src["heading"] and not out["heading"]:
        errors.append("heading  the edition has no chapter heading")
    pairs = [(n, x[1], y[1]) for n, (x, y) in enumerate(zip(s, t), 1) if x[0] == "p"]

    alien = main_script(" ".join(x for _, x, _ in pairs))
    if alien != main_script(" ".join(y for _, _, y in pairs)):
        alts = [(f"{n}", b[2]) for n, b in enumerate(out["blocks"], 1) if b[0] == "image"]
        texts = [("heading", out["heading"]), ("title", front_value(out["front"], "title"))]
        for n, y in texts + alts + [(f"{n}", y) for n, _, y in pairs]:
            left = [w for w in re.findall(r"\w+", y) if any(script_of(c) == alien for c in w)]
            if left:
                errors.append(f"untranslated  {n}: {', '.join(left[:6])}")
    else:
        errors += [f"untranslated  {n}: the same as the source" for n, x, y in pairs if x == y and len(x) >= LONG]

    ratios = [(n, len(y) / len(x)) for n, x, y in pairs if len(x) >= LONG]
    if len(ratios) >= 3:
        mid = statistics.median(r for _, r in ratios)
        look += [f"length  {n}: {r / mid:.1f} of the usual length, something {'missing' if r < mid else 'added'}?"
                 for n, r in ratios if not LOW <= r / mid <= HIGH]
    for n, x, y in pairs:
        gone = [d for d in re.findall(r"\d+", x) if d not in re.findall(r"\d+", y)]
        if gone:
            look.append(f"number  {n}: {', '.join(gone)}")
        if e.lang == "en" and re.match(r"[—–-]\s?\w", y):
            look.append(f"dash  {n}: opens with a dialogue dash, English uses quotation marks")
    for r in glossary(e.home):
        target = [re.compile(rf"(?<!\w){re.escape(v)}", re.I) for v in cell(r, "target")]
        match = [stem(m) for m in cell(r, "match")]
        for n, x, y in pairs:
            errors += [f"glossary  {n}: «{v}», the glossary says «{r['target']}»" for v in cell(r, "avoid")
                       if stem(v).search(y)]
            if any(m.search(x) for m in match) and not any(v.search(y) for v in target):
                look.append(f"term  {n}: no «{r['target']}» for {cell(r, 'match')[0]}; a pronoun may carry it")
    return report(errors, look)


def report(errors: list[str], look: list[str]) -> int:
    for title, items in (("ERROR", errors), ("look", look)):
        for item in items:
            print(f"{title}  {item}")
    print(f"errors={len(errors)} look={len(look)}")
    return 1 if errors else 0


def cmd_stale(e: Edition, a) -> int:
    e.need(e.frozen)
    old, new = e.blocks(e.frozen), e.blocks(e.source)
    titles = [parse_chapter(p)["heading"] for p in (e.frozen, e.source)]
    if titles[0] != titles[1]:
        print(f"heading:\n  - {titles[0]}\n  + {titles[1]}")
    changed = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        changed += 1
        print(f"{op} edition blocks {i1 + 1}-{i2}:" if i2 > i1 else f"insert after edition block {i1}:")
        print("\n".join([f"  - {show(b)}" for b in old[i1:i2]] + [f"  + {show(b)}" for b in new[j1:j2]]))
    print(f"changes={changed + (titles[0] != titles[1])}")
    return 1 if changed or titles[0] != titles[1] else 0


def cmd_status(a) -> int:
    root = Path.cwd()
    langs = editions(root)
    if not langs:
        raise PlanError("no `editions:` in SERIES.md, for example: editions: [en, fr, es]")
    book, behind = resolve_book(root, a.book), 0
    print(f"| chapter | {' | '.join(langs)} |\n|{'---|' * (len(langs) + 1)}")
    for path in sorted((book / "drafts").glob("ch*.md")):
        final = front_value(parse_chapter(path)["front"], "status") == "final"
        states = []
        for lang in langs:
            e = Edition(root, lang, int(path.name[2:4]), int(book.name))
            if not e.path.is_file() or not e.frozen.is_file():
                states.append("missing" if final else "—")
            else:
                same = e.blocks(e.frozen) == e.blocks(e.source) \
                    and parse_chapter(e.frozen)["heading"] == parse_chapter(e.source)["heading"]
                states.append("ok" if same else "stale")
        behind += sum(s in ("missing", "stale") for s in states)
        print(f"| {path.stem}{'' if final else ' (not final)'} | {' | '.join(states)} |")
    print(f"behind={behind}")
    return 1 if behind else 0


def picked(spec: str | None, blocks: list[tuple]) -> list[int]:
    paragraphs = [n for n, b in enumerate(blocks, 1) if b[0] == "p"]
    if not spec:
        return paragraphs
    wanted = set()
    for part in spec.split(","):
        m = re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*", part)
        if not m:
            raise PlanError(f"expected blocks like 1-9,14 — found '{spec}'")
        wanted |= set(range(int(m[1]), int(m[2] or m[1]) + 1))
    chosen = [n for n in paragraphs if n in wanted]
    if not chosen:
        raise PlanError(f"no paragraphs in {spec}")
    return chosen


def numbered(blocks: list[tuple], chosen: list[int]) -> str:
    return "\n\n".join(f"[[{n}]] {blocks[n - 1][1]}" for n in chosen)


def cmd_back(e: Edition, a) -> int:
    e.need(e.path)
    a.dir.mkdir(parents=True, exist_ok=True)
    blocks = e.blocks(e.path)
    language = read_series(Path.cwd()).get("book_language", "ru")
    out = a.dir / "back.prompt.md"
    out.write_text(f"""Translate every numbered paragraph below into the language `{language}`. Open no other file.
Be literal about facts: who does what to whom, in what order, how many, what is said and what is only hinted.
Where the text is ambiguous or odd, keep it ambiguous or odd; do not repair it. Keep names as they stand.
Answer with the same numbers, `[[N]] text`, one per paragraph, and nothing else.

---

{numbered(blocks, picked(a.blocks, blocks))}
""", encoding="utf-8")
    print(f"wrote {out}")
    return 0


def cmd_same(e: Edition, a) -> int:
    e.need(e.frozen, e.path)
    reply, asked = a.dir / "back.md", a.dir / "back.prompt.md"
    for p in (asked, reply):
        if not p.is_file():
            raise PlanError(f"missing {p}")
    def ids(p: Path) -> list[int]:
        return [int(n) for n in re.findall(r"(?m)^\[\[(\d+)\]\]", p.read_text(encoding="utf-8"))]
    if ids(reply) != ids(asked):
        raise PlanError(f"{reply} does not answer paragraph by paragraph: {len(ids(asked))} asked, {len(ids(reply))} found")
    allowed = "\n".join(f"- {r.get('source') or r['match']} → {r['target']}. {r.get('note', '')}".rstrip()
                        for r in glossary(e.home))
    sheet = e.home / "SHEET.md"
    out = a.dir / "same.prompt.md"
    out.write_text(f"""{TASKS['same']}

---

# Allowed changes

{sheet.read_text(encoding='utf-8').strip() if sheet.is_file() else ''}

{allowed}

---

# TARGET: the original

{numbered(e.blocks(e.frozen), ids(asked))}

---

# The edition, said back

{reply.read_text(encoding='utf-8').strip()}
""", encoding="utf-8")
    print(f"wrote {out}; its reply goes to: readers.py add {e.frozen.relative_to(Path.cwd())} --check same")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    commands = {"prepare": cmd_prepare, "terms": cmd_terms, "check": cmd_check, "stale": cmd_stale,
                "back": cmd_back, "same": cmd_same, "status": None}
    for name, run in commands.items():
        p = sub.add_parser(name)
        p.add_argument("--book", type=int)
        p.set_defaults(run=run)
        if name == "status":
            continue
        p.add_argument("--lang", required=True)
        p.add_argument("--chapter", type=int, required=True)
        if name == "prepare":
            p.add_argument("--refreeze", action="store_true")
        if name in ("back", "same"):
            p.add_argument("--dir", type=Path, required=True)
        if name == "back":
            p.add_argument("--blocks")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "status":
            return cmd_status(a)
        return a.run(Edition(Path.cwd(), a.lang, a.chapter, a.book), a)
    except PlanError as err:
        print(f"cannot run: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
