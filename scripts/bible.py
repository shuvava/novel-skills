#!/usr/bin/env python3
"""What can be counted about the health of a series' bible — standard library only. Changes nothing.

    bible.py [--book N]

One finding per line, `<key>  <explanation>`: broken citations, rules without a price or a limit, thin
characters, facts that wait for the author, chapters nobody closed. `plan.py check` covers the plan.
Exit 0 = clean, 1 = findings, 2 = cannot run. Run from the series root (CONVENTIONS.md §8).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter import front_value, parse_chapter  # noqa: E402
from draft import continuity  # noqa: E402
from patterns import read_frontmatter  # noqa: E402
from plan import PlanError, read_series, read_table, resolve_book  # noqa: E402

CITE_RE = re.compile(r"\[(bible|plan|draft): ([^\]#\n]+?)\s*(?:#([^\]\n]+))?\]")
UNDECIDED_RE = re.compile(r"^\W*(не решено|not decided)", re.I)
MUST = ("Archetypes", "Want", "Stakes", "Mistakes", "Would never do")
VOICE_LINES = 3
IDEAS = 30
EXAMPLES = 20


def sections(text: str) -> dict[str, str]:
    """{heading: body} of every `## ` section."""
    parts = re.split(r"(?m)^## +(.+?)[ \t]*$", text)
    return dict(zip(parts[1::2], (p.strip() for p in parts[2::2])))


def headings(text: str) -> list[str]:
    return [re.sub(r"[*_`]", "", h).strip().lower() for h in re.findall(r"(?m)^#+ +(.+?)[ \t]*$", text)]


def cited(root: Path, kind: str, where: str, anchor: str | None) -> str | None:
    """Why a citation leads nowhere, or None."""
    m = re.fullmatch(r"b(\d+)/(.+)", where)
    if kind == "bible":
        path = root / "bible" / where
    elif not m:
        return "names no book: b01/…"
    elif kind == "plan":
        path = root / "books" / m[1] / "plan" / m[2]
    else:
        return None if list((root / "books" / m[1] / "drafts").glob(f"{m[2]}-*.md")) else "no such chapter"
    if not path.is_file():
        return "no such file"
    if anchor and not any(h.startswith(anchor.strip().lower()) for h in headings(path.read_text(encoding="utf-8"))):
        return "no such heading"
    return None


def check_citations(root: Path):
    files = [p for d in ("bible", "series") for p in sorted((root / d).rglob("*.md"))]
    files += sorted((root / "books").glob("*/plan/**/*.md"))
    for path in files:
        rel = path.relative_to(root).as_posix()
        for m in CITE_RE.finditer(path.read_text(encoding="utf-8")):
            if why := cited(root, *m.groups()):
                yield f"broken-citation:{rel}", f"{m[0]}: {why}"


def check_pages(root: Path):
    for path in sorted((root / "bible").rglob("*.md")):
        rel = path.relative_to(root / "bible")
        if rel.parts[0] == "drafted":
            continue
        key, text = rel.as_posix(), path.read_text(encoding="utf-8")
        meta, _ = read_frontmatter(text)
        parts = sections(text)
        if meta.get("tier") != "bible":
            yield f"no-tier:{key}", "frontmatter needs `tier: bible`"
        if meta.get("type") == "rule" and sum(bool(b) for b in parts.values()) < 3:
            yield f"rule-without-limits:{key}", "says less than what it does, what it costs, what it cannot do"
        if rel.parts[0] == "characters":
            for name in MUST:
                if not parts.get(name):
                    yield f"empty:{key}#{name}", "the section is missing or empty"
                elif UNDECIDED_RE.match(parts[name]):
                    yield f"undecided:{key}#{name}", "still open"
            lines = len(re.findall(r"(?m)^- .*[«\"“].+[»\"”]", parts.get("Voice", "")))
            if lines < VOICE_LINES:
                yield f"thin-voice:{key}", f"{lines} approved lines, {VOICE_LINES} at least"


def check_chapters(root: Path, book: Path):
    known = dict(continuity(root))
    chapters = sorted((int(m[1]), p) for p in (book / "drafts").glob("ch*.md") if (m := re.match(r"ch(\d+)-", p.name)))
    last = chapters[-1][0] if chapters else 0
    for ch, path in chapters:
        name = f"b{book.name}/ch{ch:02d}"
        final = front_value(parse_chapter(path)["front"], "status") == "final"
        if not final and ch < last:
            yield f"not-final:{name}", "a later chapter is written on top of it: reconcile"
        if final and name not in known:
            yield f"no-continuity:{name}", "final, but series/continuity.md has no section"
        if not (book / f"drafts/snapshots/ch{ch:02d}-v0.md").is_file():
            yield f"no-snapshot:{name}", "refine-harness cannot learn from it"
    for path in sorted((root / "bible/drafted").glob(f"b{book.name}-ch*.md")):
        m = re.search(r"-ch(\d+)", path.name)
        if m and int(m[1]) < last:
            yield f"waiting:{path.stem}", "new facts have waited since a later chapter was written"


def check_ideas(root: Path):
    path = root / "series/IDEAS.md"
    if path.is_file():
        live = sections(path.read_text(encoding="utf-8")).get("Live", "")
        rows = len([x for x in live.splitlines() if x.startswith("|")]) - 2
        if rows > IDEAS:
            yield "many-ideas", f"{rows} live ideas; past {IDEAS} nobody reads the list"
    arc = root / "series/SERIES_ARC.md"
    if arc.is_file():
        rows = read_table(arc, ("book", "start state", "end state"))
        for prev, row in zip(rows, rows[1:]):
            if not row["start state"].strip(" —-"):
                yield f"no-start:{row['book']}", f"where does it start? Book {prev['book']} ends: {prev['end state']}"


def check_harness(book: Path):
    path = book / "plan/HARNESS.md"
    if path.is_file():
        rows = [x for x in sections(path.read_text(encoding="utf-8")).get("Naturalness examples", "").splitlines()
                if x.startswith(("|", "- "))]
        if len(rows) - 2 * any(x.startswith("|") for x in rows) > EXAMPLES:
            yield f"many-examples:b{book.name}", f"more than {EXAMPLES} naturalness examples"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--book", type=int)
    a = ap.parse_args(argv)
    root = Path.cwd()
    try:
        read_series(root)
        book = resolve_book(root, a.book)
        found = [*check_citations(root), *check_pages(root), *check_chapters(root, book), *check_ideas(root), *check_harness(book)]
    except PlanError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2
    for key, message in found:
        print(f"{key}  {message}")
    print(f"pages={len([p for p in (root / 'bible').rglob('*.md') if 'drafted' not in p.parts])} findings={len(found)}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
