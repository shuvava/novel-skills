#!/usr/bin/env python3
"""What changed between the draft as it was frozen and the text the author kept — standard library only.

    edits.py [--book N] [--chapter N] [--full]

For every chapter with a snapshot: how much changed, then each change with a few words around it. A chapter
that has gone out is compared with the text first sent, so later typo fixes do not count. At the end: words
the edits keep removing, in two or more chapters. Pictures and the frontmatter are ignored.
Without --full a chapter shows its first 40 changes. Exit 0 = shown, 2 = nothing to compare.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter import parse_chapter, plain  # noqa: E402
from plan import PlanError, resolve_book  # noqa: E402
from release import Book  # noqa: E402

AROUND = 5
SHOWN = 40
REPEATS = 3  # one edit is taste, two a coincidence
SHORT = 6  # in a longer cut the sentence went, not the word


def words(path: Path) -> list[str]:
    out = []
    for block in parse_chapter(path)["blocks"]:
        if block[0] == "p":
            out += [*plain(block[1]).split(), "¶"]
    return out


def bare(word: str) -> str:
    return re.sub(r"^\W+|\W+$", "", word).lower()


def spans(a: list[str], b: list[str]) -> list[tuple[int, int, int, int]]:
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    return [tuple(op[1:]) for op in ops if op[0] != "equal"]


def joined(found: list[tuple[int, int, int, int]]) -> list[tuple[int, int, int, int]]:
    """For showing: spans that are a word or two apart are one edit."""
    out: list[tuple[int, int, int, int]] = []
    for i1, i2, j1, j2 in found:
        if out and i1 - out[-1][1] <= 2:
            out[-1] = (out[-1][0], i2, out[-1][2], j2)
        else:
            out.append((i1, i2, j1, j2))
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--book", type=int, help="default: every book of the series")
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args(argv)
    try:
        root = Path.cwd()
        numbers = [a.book] if a.book else [int(p.name) for p in sorted((root / "books").glob("[0-9][0-9]"))]
        for n in numbers:
            resolve_book(root, n)
        removed: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        compared, without = 0, []
        for b in map(Book, numbers):
            for ch in b.chapters():
                if a.chapter and ch != a.chapter:
                    continue
                name = f"b{b.dir.name}/ch{ch:02d}"
                frozen = b.dir / f"drafts/snapshots/ch{ch:02d}-v0.md"
                if not frozen.is_file():
                    without.append(name)
                    continue
                sent = b.sent(b.home_lang, ch, 1)
                kept = sent if sent.is_file() else b.text(b.home_lang, ch)
                old, new = words(frozen), words(kept)
                exact = spans(old, new)
                found = joined(exact)
                compared += 1
                touched = sum(max(i2 - i1, j2 - j1) for i1, i2, j1, j2 in exact)
                print(f"## {name}: {touched} of {len(old)} words ({100 * touched / max(len(old), 1):.0f}%), "
                      f"{len(found)} changes, against {'the text sent' if kept == sent else 'the draft'}")
                for i1, i2, j1, j2 in found if a.full else found[:SHOWN]:
                    before, after = " ".join(old[max(0, i1 - AROUND):i1]), " ".join(old[i2:i2 + AROUND])
                    print(f"- … {before} [−{' '.join(old[i1:i2])}−]{{+{' '.join(new[j1:j2])}+}} {after} …")
                if len(found) > SHOWN and not a.full:
                    print(f"- and {len(found) - SHOWN} more: --chapter {ch} --full")
                for i1, i2, j1, j2 in (x for x in exact if x[1] - x[0] <= SHORT):
                    stay = {bare(w) for w in new[j1:j2]}
                    for w in {bare(w) for w in old[i1:i2]} - stay - {""}:
                        removed[w][name] += 1
                print()
        if without:
            print(f"no snapshot, not compared: {', '.join(without)}")
        if not compared:
            raise PlanError("no chapter has a snapshot: nothing to learn from yet")
        often = sorted(((sum(c.values()), w, c) for w, c in removed.items()
                        if sum(c.values()) >= REPEATS and len(c) > 1), key=lambda x: (-x[0], x[1]))
        for total, w, c in often[:25]:
            print(f"often removed: «{w}» {total} ({', '.join(f'{k} {v}' for k, v in c.items())})")
        print(f"chapters={compared}")
        return 0
    except PlanError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
