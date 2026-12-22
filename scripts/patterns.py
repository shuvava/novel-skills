#!/usr/bin/env python3
"""Pattern-library toolkit for the `novel` plugin — standard library only.

A pattern card is one Markdown file, `cards/<type>/<slug>.md` in the library repo, with YAML-ish
frontmatter (id, type, source, status, optional spike) and seven layers in this order:

    ## 1. Turn   ## 2. Cover   ## 3. Beats   ## 4. Moves   ## 5. Never   ## 6. Sound   ## 7. Anchors

Hard rules = every line of `5. Never` + every `6. Sound` line starting with `HARD:`.
Run from the project root (CONVENTIONS.md §8).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

LAYERS = [
    ("turn", "1. Turn"),
    ("cover", "2. Cover"),
    ("beats", "3. Beats"),
    ("moves", "4. Moves"),
    ("never", "5. Never"),
    ("sound", "6. Sound"),
    ("anchors", "7. Anchors"),
]
STATUSES = ("draft", "approved")
MAX_ANCHOR_WORDS = 25
QUOTE_RE = re.compile(r"«[^»]+»|\"[^\"]+\"|“[^”]+”")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?(.*)\Z", re.S)


@dataclass
class Card:
    id: str
    type: str
    source: list[str]
    status: str
    spike: str | None
    layers: dict[str, list[str]] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)  # layer headings in file order
    path: Path | None = None


def _value(raw: str):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        return [_value(x) for x in raw[1:-1].split(",") if x.strip()]
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return raw


def read_frontmatter(text: str) -> tuple[dict, str]:
    """Return ({key: value}, body). Supports `key: value`, `key: [a, b]` and quoted strings."""
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#") or ":" not in line or line.startswith(" "):
            continue
        key, _, raw = line.partition(":")
        meta[key.strip()] = _value(raw.split(" #")[0])
    return meta, m.group(2)


def _items(lines: list[str]) -> list[str]:
    """One item per bullet; a line that wraps onto the next one is still the same item."""
    out: list[str] = []
    open_item = False  # does the previous line belong to an item this line can continue?
    for line in lines:
        s = line.strip()
        bullet = s.startswith(("- ", "* "))
        if bullet:
            s = s[2:].strip()
        if not s:
            open_item = False
        elif open_item and not bullet:
            out[-1] += " " + s
        else:
            out.append(s)
            open_item = True
    return out


def parse_card(path: Path) -> Card:
    text = Path(path).read_text(encoding="utf-8")
    meta, body = read_frontmatter(text)
    sections: dict[str, list[str]] = {}
    order: list[str] = []
    current = None
    for line in body.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            order.append(current)
            sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    source = meta.get("source", [])
    if isinstance(source, str):
        source = [source] if source else []
    layers = {key: _items(sections[head]) for key, head in LAYERS if head in sections}
    return Card(
        id=str(meta.get("id", "")),
        type=str(meta.get("type", "")),
        source=list(source),
        status=str(meta.get("status", "")),
        spike=meta.get("spike") or None,
        layers=layers,
        order=order,
        path=Path(path),
    )


def hard_rules(card: Card) -> list[str]:
    rules = list(card.layers.get("never", []))
    for line in card.layers.get("sound", []):
        if line.startswith("HARD:"):
            rules.append(line[len("HARD:"):].strip())
    return rules


def _path_id(path: Path) -> str | None:
    parts = Path(path).with_suffix("").parts
    if len(parts) >= 3 and parts[-3] == "cards":
        return f"{parts[-2]}/{parts[-1]}"
    return None


def validate_card(path: Path, library: Path | None = None) -> list[str]:
    """Return a list of errors; an empty list means the card is valid."""
    card = parse_card(path)
    errors: list[str] = []
    for key in ("id", "type", "status"):
        if not getattr(card, key):
            errors.append(f"frontmatter: missing {key}")
    if not card.source:
        errors.append("frontmatter: missing source")
    if card.status and card.status not in STATUSES:
        errors.append("status must be draft or approved")
    pid = _path_id(path)
    if card.id and pid and card.id != pid:
        errors.append(f"id {card.id} does not match path {pid}")
    if card.id and card.type and not card.id.startswith(card.type + "/"):
        errors.append(f"id {card.id} does not start with type {card.type}/")

    heads = [h for _, h in LAYERS]
    for head in heads:
        if head not in card.order:
            errors.append(f"missing layer: {head}")
    present = [h for h in card.order if h in heads]
    if present != [h for h in heads if h in present]:
        errors.append("layers out of order: expected " + ", ".join(heads))
    for key, head in LAYERS:
        if head in card.order and not card.layers.get(key):
            errors.append(f"layer {head} is empty")

    anchors = card.layers.get("anchors", [])
    if "7. Anchors" in card.order and not 2 <= len(anchors) <= 4:
        errors.append(f"anchors: need 2-4, found {len(anchors)}")
    for i, anchor in enumerate(anchors, 1):
        n = len(anchor.split())
        if n > MAX_ANCHOR_WORDS:
            errors.append(f"anchor {i} has {n} words (max {MAX_ANCHOR_WORDS})")
    for i, move in enumerate(card.layers.get("moves", []), 1):
        quotes = QUOTE_RE.findall(move)
        if not quotes:
            errors.append(f"move {i} has no quoted evidence")
        for q in quotes:
            n = len(q[1:-1].split())
            if n > MAX_ANCHOR_WORDS:
                errors.append(f"move {i} quote has {n} words (max {MAX_ANCHOR_WORDS})")

    if library is not None:
        for sid in card.source:
            if not (Path(library) / "samples" / f"{sid}.md").is_file():
                errors.append(f"source {sid}: samples/{sid}.md not found")
    return errors


class LibraryNotFound(Exception):
    pass


class IndexBuildError(ValueError):
    pass


def _expand(raw: str, env) -> Path:
    if raw == "~" or raw.startswith("~/"):
        home = env.get("HOME") or str(Path.home())
        raw = home + raw[1:]
    return Path(raw)


def _is_library(p: Path) -> bool:
    return (p / "cards").is_dir() and (p / "INDEX.md").is_file()


def resolve_library(arg: str | None, cwd: Path, env) -> Path:
    """First hit wins: --library → $NOVEL_PATTERNS → SERIES.md `patterns_library:` → the cwd."""
    cwd = Path(cwd)
    tried = []
    if arg:
        p = _expand(arg, env)
        if p.is_dir():
            return p
        raise LibraryNotFound(f"--library {arg}: not a directory")
    else:
        tried.append("--library: not given")
    if env.get("NOVEL_PATTERNS"):
        p = _expand(env["NOVEL_PATTERNS"], env)
        if p.is_dir():
            return p
        raise LibraryNotFound(f"NOVEL_PATTERNS {env['NOVEL_PATTERNS']}: not a directory")
    else:
        tried.append("NOVEL_PATTERNS: not set")
    series = cwd / "SERIES.md"
    if series.is_file():
        meta, _ = read_frontmatter(series.read_text(encoding="utf-8"))
        raw = meta.get("patterns_library")
        if raw:
            p = _expand(str(raw), env)
            if not p.is_absolute():
                p = (cwd / p).resolve()
            if p.is_dir():
                return p
            tried.append(f"SERIES.md patterns_library {raw}: not a directory")
        else:
            tried.append("SERIES.md: no patterns_library key")
    else:
        tried.append(f"SERIES.md: none in {cwd}")
    if _is_library(cwd):
        return cwd
    tried.append(f"cwd {cwd}: has no cards/ and INDEX.md")
    raise LibraryNotFound("pattern library not found; looked at:\n  " + "\n  ".join(tried))


def _first_turn(card: Card) -> str:
    turn = card.layers.get("turn", [])
    return turn[0] if turn else ""


def build_index(library: Path) -> str:
    library = Path(library)
    problems: list[str] = []
    seen: dict[str, Path] = {}
    by_type: dict[str, list[tuple[str, Path, Card]]] = {}
    for path in sorted((library / "cards").glob("*/*.md")):
        rel = path.relative_to(library)
        errs = validate_card(path, library)
        problems += [f"{rel}: {e}" for e in errs]
        card = parse_card(path)
        if card.id in seen:
            problems.append(f"duplicate id {card.id}: {seen[card.id]} and {rel}")
        else:
            seen[card.id] = rel
        by_type.setdefault(card.type or path.parent.name, []).append((card.id, rel, card))
    if problems:
        raise IndexBuildError("cannot build INDEX.md:\n  " + "\n  ".join(problems))
    lines = ["# Pattern cards", ""]
    if not by_type:
        lines.append("(no cards yet)")
    for ctype in sorted(by_type):
        lines += [f"## {ctype}", ""]
        for cid, rel, card in sorted(by_type[ctype], key=lambda x: x[0]):
            lines.append(f"- [{cid}]({rel.as_posix()}) — {card.status} — {_first_turn(card)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


_WORD_RE = re.compile(r"\w+")
_ACCENTS = dict.fromkeys([0x0300, 0x0301, 0x0308])  # grave, acute (stress), diaeresis (ё)
_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff"))


def normalise_words(text: str) -> list[str]:
    """Lowercase, ё→е, strip stress marks and invisible characters; every hyphen, dash and punctuation
    mark is a word break, so `кто-то`, `кто–то` and `кто то` normalise alike."""
    text = unicodedata.normalize("NFD", text.translate(_INVISIBLE)).translate(_ACCENTS)
    text = unicodedata.normalize("NFC", text)  # keeps й: only stress marks and ё's dots go
    return _WORD_RE.findall(text.lower().replace("ё", "е"))


def shared_runs(text: str, source: str, min_words: int = 8) -> list[str]:
    """Maximal runs of ≥ min_words consecutive normalised words found in both texts, in text order."""
    a, b = normalise_words(text), normalise_words(source)
    if len(a) < min_words or len(b) < min_words:
        return []
    grams: dict[tuple[str, ...], list[int]] = {}
    for j in range(len(b) - min_words + 1):
        grams.setdefault(tuple(b[j:j + min_words]), []).append(j)
    runs: list[str] = []
    i = 0
    while i <= len(a) - min_words:
        starts = grams.get(tuple(a[i:i + min_words]))
        if not starts:
            i += 1
            continue
        best = 0
        for j in starts:
            n = min_words
            while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]:
                n += 1
            best = max(best, n)
        runs.append(" ".join(a[i:i + best]))
        i += best
    return runs


def _strip_frontmatter(text: str) -> str:
    return read_frontmatter(text)[1]


def main(argv: list[str]) -> int:
    import argparse
    import os
    import sys

    ap = argparse.ArgumentParser(prog="patterns.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate", help="check a card; report an approved card with the same id")
    p.add_argument("card", type=Path)
    p = sub.add_parser("index", help="write INDEX.md, or --check that it is current")
    p.add_argument("--check", action="store_true")
    p = sub.add_parser("overlap", help="print runs of N+ words shared with a sample")
    p.add_argument("text", type=Path)
    p.add_argument("--sample", required=True)
    p.add_argument("--min-words", type=int, default=8)
    p = sub.add_parser("hard", help="print a card's hard rules")
    p.add_argument("card", type=Path)
    for name in ("validate", "index", "overlap", "hard"):
        sub.choices[name].add_argument("--library")
    a = ap.parse_args(argv)

    if a.cmd == "hard":
        for rule in hard_rules(parse_card(a.card)):
            print(rule)
        return 0
    try:
        lib = resolve_library(a.library, Path.cwd(), os.environ)
    except LibraryNotFound as e:
        print(e, file=sys.stderr)
        return 2

    if a.cmd == "validate":
        errors = validate_card(a.card, lib)
        card = parse_card(a.card)
        existing = lib / "cards" / f"{card.id}.md" if card.id else None
        if existing and existing.is_file() and existing.resolve() != a.card.resolve():
            errors.append(f"EXISTS {parse_card(existing).status} {card.id}")
        if errors:
            print("\n".join(errors))
            return 1
        print(f"OK {card.id}")
        return 0

    if a.cmd == "index":
        try:
            text = build_index(lib)
        except IndexBuildError as e:
            print(e, file=sys.stderr)
            return 1
        index = lib / "INDEX.md"
        if a.check:
            current = index.read_text(encoding="utf-8") if index.is_file() else ""
            if current != text:
                print("INDEX.md is stale; run: patterns.py index")
                return 1
            print("INDEX.md is current")
            return 0
        index.write_text(text, encoding="utf-8")
        print(f"wrote {index}")
        return 0

    sample = lib / "samples" / f"{a.sample}.md"
    if not sample.is_file():
        print(f"sample not found: {sample}", file=sys.stderr)
        return 2
    runs = shared_runs(
        _strip_frontmatter(a.text.read_text(encoding="utf-8")),
        _strip_frontmatter(sample.read_text(encoding="utf-8")),
        a.min_words,
    )
    for run_ in runs:
        print(run_)
    return 1 if runs else 0


if __name__ == "__main__":
    import sys

    sys.exit(main(sys.argv[1:]))
