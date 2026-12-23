#!/usr/bin/env python3
"""Chapter toolkit for the `novel` plugin — standard library only.

    draft.py brief  --chapter N [--book N] [--scene ch03.1] [--library PATH]
    draft.py check  --chapter N [--book N] [--library PATH]
    draft.py freeze --chapter N [--book N]

`brief` prints everything a drafter needs, in one read: the rows around the chapter, its scenes, each
card or lesson in full, the people present, what earlier chapters established, and the moves already
used. `--scene` prints one scene for a fresh writer. `BLOCKED` lines come first; exit 1 when there are any.
`check` runs what can be counted over a draft. `freeze` keeps Claude's untouched version, once.

Run from the series root (CONVENTIONS.md §8).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from patterns import (  # noqa: E402
    LibraryNotFound, _strip_frontmatter, hard_rules, normalise_words, parse_card,
    resolve_library, shared_runs,
)
from plan import (  # noqa: E402
    PlanError, card_problem, character_pages, find_page, is_none, names, read_chapters, read_scenes, read_series, resolve_book,
)

SELF_RUN = 7  # words in a row shared with an earlier chapter


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip() if path.is_file() else ""


def split_cards(scene: dict) -> list[str]:
    return [] if is_none(scene.get("Card", "")) else [c.strip() for c in scene["Card"].split(",")]


def chapter_file(book: Path, ch: int) -> Path:
    found = sorted((book / "drafts").glob(f"ch{ch:02d}-*.md"))
    if len(found) != 1:
        raise PlanError(f"expected one draft {book}/drafts/ch{ch:02d}-<slug>.md, found {len(found)}")
    return found[0]


def continuity(root: Path) -> list[tuple[str, str]]:
    """`## b01/ch03` sections of series/continuity.md, in file order."""
    parts = re.split(r"(?m)^## (b\d+/ch\d+)\b.*$", _text(root / "series/continuity.md"))
    return list(zip(parts[1::2], (p.strip() for p in parts[2::2])))


def part_of(outline: str, ch: int) -> str:
    """The `### Part …` block whose heading names a chapter range with `ch` in it."""
    for block in re.split(r"(?m)^(?=### )", outline):
        head = block.split("\n", 1)[0]
        m = re.search(r"ch\s*(\d+)\s*[-–—]\s*(?:ch\s*)?(\d+)", head)
        if m and int(m[1]) <= ch <= int(m[2]):
            return re.split(r"(?m)^## ", block)[0].strip()
    return ""


def show_scene(s: dict) -> str:
    title = s.get("title", "")
    return f"### {s['id']}{' — ' + title if title else ''}\n" + "\n".join(
        f"- **{k}:** {v}" for k, v in s.items() if k not in ("id", "ch", "title") and not is_none(v))


def cmd_brief(args) -> int:
    root = Path.cwd()
    cfg, book = read_series(root), resolve_book(root, args.book)
    ch = args.chapter
    rows = {r["ch"]: r for r in read_chapters(book / "plan/chapters.md")}
    if ch not in rows:
        raise PlanError(f"chapter {ch} is not in chapters.md")
    everything = read_scenes(book / "plan/scenes")
    scenes = [s for s in everything if s["ch"] == ch]
    if args.scene:
        scenes = [s for s in scenes if s["id"] == args.scene]
        if not scenes:
            raise PlanError(f"no scene {args.scene} in chapter {ch}")
    blocked, out = [], []
    if not scenes:
        blocked.append("no scenes planned for this chapter: run plan-book step 6")
    style = _text(root / "bible/style.md")
    if not style:
        blocked.append("no bible/style.md: run the voice trial (write-chapter)")

    def section(title: str, body: str):
        if body:
            out.append(f"# {title}\n\n{body}")

    section("How this book sounds — bible/style.md", _strip_frontmatter(style).strip())
    if not args.scene:
        near = [f"- ch{r['ch']:02d} «{r['title']}» — {r['event']} → {r['change']} "
                f"(lines: {', '.join(r['lines']) or '—'}; promises: {', '.join(r['promises']) or '—'}; "
                f"tension {r['tension']}; ending: {r['ending']})"
                for c, r in rows.items() if ch - 1 <= c <= ch + 2]
        section("Chapter rows: previous, this one, next two", "\n".join(near))
        section("The part this chapter is in", part_of(_text(book / "plan/outline.md"), ch))
        section("Learned rules — HARNESS.md", _text(book / "plan/HARNESS.md"))
    else:
        section("What this chapter does", f"{rows[ch]['event']} → {rows[ch]['change']}")
    section("Scenes", "\n\n".join(show_scene(s) for s in scenes))

    try:
        library = resolve_library(args.library, root, os.environ)
    except LibraryNotFound as e:
        library = None
        if any(split_cards(s) for s in scenes):
            blocked.append(str(e).splitlines()[0])
    cards = list(dict.fromkeys(c for s in scenes for c in split_cards(s)))
    ledger = continuity(root)
    for card in cards if library else []:
        where = ", ".join(s["id"] for s in scenes if card in split_cards(s))
        problem = card_problem(card, library, cfg)
        if problem:
            blocked.append(f"{card} ({where}): {problem}")
            continue
        if card.startswith("lesson/"):
            section(f"Request for {where} — {card}", _strip_frontmatter(_text(library / "lessons" / f"{card[7:]}.md")).strip())
        else:
            body = re.sub(r"(?ms)^## 7\. Anchors.*\Z", "", _strip_frontmatter(_text(library / "cards" / f"{card}.md"))).strip()
            section(f"Card for {where} — {card}", body)
        used = [f"- {key}: {line.split(':', 1)[1].strip()}" for key, text in ledger for line in text.splitlines()
                if line.startswith(f"- {card}:")]
        section(f"Moves already spent on {card} — do not repeat them", "\n".join(used))

    pages = character_pages(root)
    people = list(dict.fromkeys(n for s in scenes for n in names(s.get("Present", ""))))
    for person in people:
        page = find_page(pages, person)
        if page:
            section(f"Who: {person}", _strip_frontmatter(_text(page)).strip())
        else:
            blocked.append(f"{person} has no page in bible/characters/, or more than one fits: develop-character")
    cited = dict.fromkeys(p for s in scenes for p in re.findall(r"\[bible:\s*([^\]#]+?)\s*(?:#[^\]]*)?\]", s.get("Depends on", "")))
    for page in cited:
        path = root / "bible" / page
        if path in pages.values():
            continue
        if path.is_file():
            section(f"World: {page}", _strip_frontmatter(_text(path)).strip())
        else:
            blocked.append(f"bible/{page} is cited and does not exist")
    if not args.scene:
        section("Earlier chapters — series/continuity.md",
                "\n\n".join(f"## {key}\n{text}" for key, text in ledger[-2:]))
        older = [f"- {key}: {line[2:]}" for key, text in ledger[:-2] for line in text.splitlines()
                 if line.startswith("- fact:")]
        section("Older facts", "\n".join(older))

    for reason in blocked:
        print(f"BLOCKED: {reason}")
    if blocked:
        print()
    print("\n\n".join(out))
    return 1 if blocked else 0


def prose(path: Path) -> str:
    text = _strip_frontmatter(path.read_text(encoding="utf-8"))
    return "\n".join(line for line in text.splitlines() if not line.startswith(("#", "![")))


def cmd_check(args) -> int:
    root = Path.cwd()
    cfg, book = read_series(root), resolve_book(root, args.book)
    path = chapter_file(book, args.chapter)
    text = prose(path)
    words = len(normalise_words(text))
    problems = []
    target = str(cfg.get("chapter_words", ""))
    m = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", target)
    if m and not int(m[1]) <= words <= int(m[2]):
        problems.append(f"length  {words} words, chapter_words is {target}")
    if re.search(r"\b(TODO|TBD|XXX)\b|\[\.\.\.\]|<!--", text):
        problems.append("placeholder  the draft has an unfinished mark")

    scenes = [s for s in read_scenes(book / "plan/scenes") if s["ch"] == args.chapter]
    cards = list(dict.fromkeys(c for s in scenes for c in split_cards(s) if not c.startswith("lesson/")))
    if cards:
        try:
            library = resolve_library(args.library, root, os.environ)
        except LibraryNotFound as e:
            raise PlanError(str(e)) from None
        for cid in cards:
            card_path = library / "cards" / f"{cid}.md"
            if not card_path.is_file():
                raise PlanError(f"no such card: {cid}")
            card = parse_card(card_path)
            for sample in card.source:
                sample_path = library / "samples" / f"{sample}.md"
                if not sample_path.is_file():
                    problems.append(f"unchecked  sample {sample} of {cid} is missing")
                    continue
                for run in shared_runs(text, _strip_frontmatter(_text(sample_path))):
                    problems.append(f"copied  from {sample}: «{run}»")
            for line in card.layers.get("anchors", []) + card.layers.get("moves", []):
                for quote in re.findall(r"«([^»]+)»", line) or [line]:
                    for run in shared_runs(text, quote, 5):
                        problems.append(f"copied  from the card {cid}: «{run}»")
    for other in sorted((root / "books").glob("*/drafts/ch*.md")):
        if other.resolve() == path.resolve():
            continue
        if (other.parent.parent.name, other.name) > (book.name, path.name):
            continue
        for run in shared_runs(text, prose(other), SELF_RUN):
            problems.append(f"repeated  from {other.parent.parent.name}/{other.name[:4]}: «{run}»")
    for p in dict.fromkeys(problems):
        print(p)
    print(f"words={words} problems={len(dict.fromkeys(problems))}")
    rules = [(cid, r) for cid in cards for r in hard_rules(parse_card(library / "cards" / f"{cid}.md"))]
    if rules:
        print("\nHard rules to check by reading, one verdict each:")
        for cid, rule in rules:
            print(f"- [{cid}] {rule}")
    return 1 if problems else 0


def cmd_freeze(args) -> int:
    path = chapter_file(resolve_book(Path.cwd(), args.book), args.chapter)
    copy = path.parent / "snapshots" / f"ch{args.chapter:02d}-v0.md"
    if copy.exists():
        raise PlanError(f"{copy.name} is already frozen: what the author changes now is an edit, not a new v0")
    copy.parent.mkdir(exist_ok=True)
    shutil.copyfile(path, copy)
    print(f"frozen {copy}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, run in (("brief", cmd_brief), ("check", cmd_check), ("freeze", cmd_freeze)):
        p = sub.add_parser(name)
        p.add_argument("--chapter", type=int, required=True)
        p.add_argument("--book", type=int)
        if name != "freeze":
            p.add_argument("--library")
        if name == "brief":
            p.add_argument("--scene")
        p.set_defaults(run=run)
    args = ap.parse_args(argv)
    try:
        return args.run(args)
    except PlanError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
