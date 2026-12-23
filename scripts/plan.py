#!/usr/bin/env python3
"""Book-plan toolkit for the `novel` plugin — standard library only.

    plan.py init  --title T [--language ru] [--library PATH] [--book N]   # scaffold; never overwrites
    plan.py check [--book N] [--library PATH]                            # every countable plan check

Run from the series root (CONVENTIONS.md §8). File formats: skills/plan-book/references/files.md.

`check` prints one line per finding, `<key>  <explanation>`. The key is stable: a deliberate break is
recorded by putting it in the book's choices.md. Exit 0 = nothing open, 1 = findings, 2 = cannot check.
What needs judgement (part checks, conflicts with the bible, causes) stays with the skill.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from patterns import LibraryNotFound, parse_card, read_frontmatter, resolve_library  # noqa: E402

THRESHOLDS = {"promise_gap": 8, "line_gap": 6, "flat_gap": 4}
PEAK = 4  # tension 1-5; 4 and 5 are peaks
ACTION_TYPES = {"action", "fight"}
ROMANCE_TYPES = {"romance", "romance-moment"}
SCENE_FIELDS = ("POV", "Goal", "Conflict", "Outcome", "Value", "Point", "Lines", "Type", "Card", "Present")
NONE = {"", "-", "—", "none", "нет"}
SURVIVAL_RE = re.compile(r"^(to )?(survive|stay alive|survival|life|выжить|выживание|жизнь|остаться в живых)\W*$", re.I)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)

PROMISES = "| id | promise | owed scene | payoff by |\n|---|---|---|---|\n"
LINES = "| id | line | type | start | end |\n|---|---|---|---|---|\n"
CHAPTERS = "| ch | title | pov | event | change | lines | promises | tension | ending |\n|---|---|---|---|---|---|---|---|---|\n"


class PlanError(Exception):
    pass


def _read(path: Path) -> str:
    try:
        return COMMENT_RE.sub(lambda m: "\n" * m[0].count("\n"), path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise PlanError(f"missing file: {path}") from None


def is_none(value: str) -> bool:
    return value.strip().lower() in NONE


def read_table(path: Path, required: tuple[str, ...]) -> list[dict[str, str]]:
    """Rows of the first Markdown table that has every `required` column. `\\|` is a literal bar."""
    header = None
    rows = []
    for n, line in enumerate(_read(path).splitlines(), 1):
        s = line.strip()
        if not s.startswith("|"):
            if header:
                break
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s.strip()[1:].removesuffix("|"))]
        if header is None:
            if set(required) <= {c.lower() for c in cells}:
                header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        if len(cells) != len(header):
            raise PlanError(f"{path}:{n}: {len(cells)} cells, the header has {len(header)}")
        rows.append(dict(zip(header, cells)))
    if header is None:
        raise PlanError(f"{path}: no table with columns {', '.join(required)}")
    return rows


def read_series(root: Path) -> dict:
    """SERIES.md frontmatter, with `default_patterns:` as a nested {type: card} map."""
    text = _read(root / "SERIES.md")
    meta, _ = read_frontmatter(text)
    defaults, inside = {}, False
    for line in text.split("\n---", 1)[0].splitlines():
        if line.startswith("default_patterns:"):
            inside = True
        elif inside and line.startswith((" ", "\t")) and ":" in line:
            key, _, value = line.partition(":")
            defaults[key.strip()] = value.split(" #")[0].strip()
        elif line.strip():
            inside = False
    meta["default_patterns"] = defaults
    patterns = meta.get("patterns") or []
    meta["patterns"] = [patterns] if isinstance(patterns, str) else patterns
    for key, default in THRESHOLDS.items():
        try:
            meta[key] = int(meta.get(key, default))
        except ValueError:
            raise PlanError(f"SERIES.md: {key} must be a number") from None
    return meta


def refs(cell: str, done: str = "closed") -> dict[str, bool]:
    """`P1, P2=paid` → {P1: False, P2: True}; the flag means the `done` mark is set."""
    out = {}
    for part in cell.split(","):
        if is_none(part):
            continue
        name, _, mark = part.strip().partition("=")
        if mark.strip() not in ("", done):
            raise PlanError(f"unknown mark in '{part.strip()}': use ={done}")
        out[name.strip()] = bool(mark)
    return out


def read_chapters(path: Path) -> list[dict]:
    rows = read_table(path, ("ch", "event", "change", "lines", "promises", "tension", "ending"))
    if not rows:
        raise PlanError(f"{path}: no chapters yet")
    for i, row in enumerate(rows, 1):
        where = f"{path}: ch {row['ch']}"
        if not row["ch"].isdigit() or int(row["ch"]) != i:
            raise PlanError(f"{where}: expected chapter {i}; numbers run from 1 without gaps")
        if row["tension"] not in {"1", "2", "3", "4", "5"}:
            raise PlanError(f"{where}: tension must be 1-5, found '{row['tension']}'")
        row["ch"] = i
        try:
            row["lines"], row["promises"] = refs(row["lines"]), refs(row["promises"], "paid")
        except PlanError as e:
            raise PlanError(f"{where}: {e}") from None
    return rows


def _ids(path: Path, name: str) -> dict[str, dict]:
    out = {}
    for row in read_table(path, ("id", name)):
        if row["id"] in out:
            raise PlanError(f"{path}: id {row['id']} is used twice")
        out[row["id"]] = row
    return out


def _span(a: int, b: int) -> str:
    return f"ch{a:02d}-ch{b:02d}"


def check_book(chapters: list[dict], promises: dict, lines: dict, s_promises: dict, s_lines: dict, cfg: dict):
    """Yield (key, message) for the whole-book checks."""
    last = len(chapters)
    for row in chapters:
        for col in ("event", "change", "ending"):
            if is_none(row[col]):
                yield f"empty-{col}:ch{row['ch']:02d}", f"the chapter row has no {col}"
        for kind, known in (("promise", promises | s_promises), ("line", lines | s_lines)):
            for ref in row[kind + "s"]:
                if ref not in known:
                    yield f"unknown-{kind}:{ref}:ch{row['ch']:02d}", f"{ref} is not defined in {kind}s.md"

    for pid in promises | s_promises:
        seen = [(r["ch"], r["promises"][pid]) for r in chapters if pid in r["promises"]]
        paid = next((ch for ch, done in seen if done), None)
        if pid in s_promises:  # may stay open across books, but every book moves it
            if not seen:
                yield f"series-promise-idle:{pid}", "no progress in the whole book"
            continue
        if paid is None:
            yield f"promise-unpaid:{pid}", "no chapter pays it off (mark it `=paid`)"
        due = re.search(r"\d+", (promises.get(pid) or {}).get("payoff by", ""))
        if paid and due and paid > int(due[0]):
            yield f"promise-late:{pid}", f"paid in chapter {paid}, due by {due[0]}"
        for ch, _ in seen:
            if paid and ch > paid:
                yield f"moved-after-end:{pid}:ch{ch:02d}", f"already paid in chapter {paid}"
        marks = [0] + [ch for ch, _ in seen if paid is None or ch <= paid]
        if paid is None:
            marks.append(last)
        for a, b in zip(marks, marks[1:]):
            if b - a > cfg["promise_gap"]:
                yield f"promise-gap:{pid}:{_span(max(a, 1), b)}", f"no progress for {b - a} chapters (limit {cfg['promise_gap']})"

    for lid in lines | s_lines:
        seen = [(r["ch"], r["lines"][lid]) for r in chapters if lid in r["lines"]]
        if not seen:
            kind = "series-line-idle" if lid in s_lines else "line-missing"
            yield f"{kind}:{lid}", "no chapter advances it"
            continue
        closed = next((ch for ch, done in seen if done), None)
        for ch, _ in seen:
            if closed and ch > closed:
                yield f"moved-after-end:{lid}:ch{ch:02d}", f"already closed in chapter {closed}"
        marks = [0] + [ch for ch, _ in seen if closed is None or ch <= closed]
        if closed is None:
            marks.append(last + 1)
        for a, b in zip(marks, marks[1:]):
            if b - a - 1 > cfg["line_gap"]:
                yield f"line-silence:{lid}:{_span(a + 1, b - 1)}", f"absent from {b - a - 1} chapters in a row (limit {cfg['line_gap']})"

    peaks = [0] + [r["ch"] for r in chapters if int(r["tension"]) >= PEAK] + [last + 1]
    for a, b in zip(peaks, peaks[1:]):
        if b - a - 1 > cfg["flat_gap"]:
            yield f"flat-stretch:{_span(a + 1, b - 1)}", f"{b - a - 1} chapters with no peak (limit {cfg['flat_gap']})"


def names(cell: str) -> list[str]:
    return [n.strip() for n in cell.split(",") if not is_none(n)]


def character_pages(root: Path) -> dict[str, Path]:
    """{name in lower case: page}, from each page's `name:`."""
    out = {}
    for path in sorted((root / "bible/characters").glob("*.md")):
        meta, _ = read_frontmatter(path.read_text(encoding="utf-8"))
        out[str(meta.get("name") or path.stem).lower()] = path
    return out


def find_page(pages: dict[str, Path], name: str) -> Path | None:
    """The page for a name as a scene spells it: in full, or by the part that only one page has."""
    name = name.lower()
    if name in pages:
        return pages[name]
    found = [path for full, path in pages.items() if name in full.split()]
    return found[0] if len(found) == 1 else None


def read_scenes(folder: Path) -> list[dict]:
    """Scenes of every `arc-*.md`: `### ch03.1 — title`, then `- **Field:** value` lines."""
    scenes, seen = [], set()
    for path in sorted(folder.glob("arc-*.md")):
        current = field = None
        for n, line in enumerate(_read(path).splitlines(), 1):
            if line.startswith("### "):
                m = re.match(r"### ch(\d+)\.(\d+)\b", line)
                if not m:
                    raise PlanError(f"{path}:{n}: a scene heading looks like `### ch03.1 — title`")
                sid = f"ch{int(m[1]):02d}.{int(m[2])}"
                if sid in seen:
                    raise PlanError(f"{path}:{n}: scene {sid} appears twice")
                seen.add(sid)
                current, field = {"id": sid, "ch": int(m[1]), "title": line[m.end():].strip(" —–-")}, None
                scenes.append(current)
            elif line.startswith("#"):
                current = None
            elif current is not None:
                m = re.match(r"\s*[-*] \*\*([^*]+?):?\*\*:?\s*(.*)", line)
                if m:
                    field = m[1].strip()
                    current[field] = m[2].strip()
                elif field and line.strip():
                    current[field] += " " + line.strip()
    return sorted(scenes, key=lambda s: (s["ch"], int(s["id"].split(".")[1])))


def card_problem(card: str, library: Path, cfg: dict) -> str | None:
    if card.startswith("lesson/"):
        return None if (library / "lessons" / f"{card[7:]}.md").is_file() else "no such lesson in the library"
    path = library / "cards" / f"{card}.md"
    if not path.is_file():
        return "no such card in the library"
    if parse_card(path).status != "approved":
        return "the card is a draft"
    if card not in cfg["patterns"] and card not in cfg["default_patterns"].values():
        return "not enabled in SERIES.md"
    return None


def check_scenes(scenes: list[dict], chapters: list[dict], known_lines: set, library: Path | None, cfg: dict, root: Path):
    by_ch = {r["ch"]: r for r in chapters}
    used: dict[str, str] = {}
    carried: dict[int, set] = {}
    pages = character_pages(root)
    unknown = dict.fromkeys(n for s in scenes for n in names(s.get("Present", "")) if not find_page(pages, n))
    for name in unknown:
        where = ", ".join(s["id"] for s in scenes if name in names(s.get("Present", "")))
        yield f"no-page:{name}", f"in {where}, no page in bible/characters/, or more than one fits"
    for s in scenes:
        sid = s["id"]
        missing = [f for f in SCENE_FIELDS if f != "Card" and is_none(s.get(f, ""))]
        if missing:
            yield f"empty-field:{sid}", "missing " + ", ".join(missing)
        if s["ch"] not in by_ch:
            yield f"orphan-scene:{sid}", "its chapter is not in chapters.md"
        elif not is_none(s.get("POV", "")) and s["POV"].lower() not in by_ch[s["ch"]].get("pov", "").lower():
            yield f"pov-mismatch:{sid}", f"the chapter row says {by_ch[s['ch']].get('pov', '')}"
        for path in re.findall(r"\[bible:\s*([^\]#]+?)\s*(?:#[^\]]*)?\]", s.get("Depends on", "")):
            if not (root / "bible" / path).is_file():
                yield f"bad-citation:{path}:{sid}", "no such page in bible/"
        value = s.get("Value", "")
        if not is_none(value):
            sides = [p.strip(" .").lower() for p in re.split(r"→|->", value)]
            if len(sides) < 2 or not all(sides) or sides[0] == sides[-1]:
                yield f"dead-scene:{sid}", f"no value shift in '{value}' (write `before → after`)"
        carried.setdefault(s["ch"], set()).update(refs(s.get("Lines", "")))
        for line in refs(s.get("Lines", "")):
            if line not in known_lines:
                yield f"unknown-line:{line}:{sid}", f"{line} is not defined in lines.md"
            elif s["ch"] in by_ch and line not in by_ch[s["ch"]]["lines"]:
                yield f"line-mismatch:{line}:{sid}", f"the chapter row does not list {line}"
        kinds = {t.strip().lower() for t in s.get("Type", "").split(",")}
        if not all(re.fullmatch(r"[a-z][a-z-]*", k) for k in kinds - {""}):
            yield f"bad-type:{sid}", f"'{s['Type']}': types are English words from files.md"
        stake = s.get("Stake", "")
        if kinds & ACTION_TYPES and (is_none(stake) or SURVIVAL_RE.match(stake)):
            yield f"unstaked-action:{sid}", "name a stake beyond survival in `Stake`"
        if kinds & ROMANCE_TYPES and is_none(s.get("Partner acts", "")):
            yield f"passive-partner:{sid}", "`Partner acts`: what does the love interest do of their own will?"
        cards = [] if is_none(s.get("Card", "")) else [c.strip() for c in s["Card"].split(",")]
        if len(cards) > 2:
            yield f"too-many-cards:{sid}", "one primary card and at most one secondary"
        for card in cards:
            problem = card_problem(card, library, cfg) if library else "the library was not found"
            if problem:
                yield f"bad-card:{card}:{sid}", problem
            if card in used and is_none(s.get("New", "")):
                yield f"repeated-card:{card}:{sid}", f"already used in {used[card]}; say in `New` what differs"
            used.setdefault(card, sid)
    covered = {s["ch"] for s in scenes}
    for ch in sorted(covered & by_ch.keys()):
        for line in by_ch[ch]["lines"]:
            if line not in carried[ch]:
                yield f"line-without-scene:{line}:ch{ch:02d}", "the chapter row moves it, no scene does"
    if covered:
        for ch in range(min(covered), max(covered) + 1):
            if ch in by_ch and ch not in covered:
                yield f"no-scenes:ch{ch:02d}", "inside the planned arc but has no scenes"


def check_bible(root: Path):
    for path in sorted((root / "bible").rglob("*.md")):
        rel = path.relative_to(root / "bible")
        if rel.parts[0] == "drafted":
            continue
        meta, _ = read_frontmatter(path.read_text(encoding="utf-8"))
        if meta.get("localization") not in ("fixed", "variable"):
            yield f"no-localization:{rel.as_posix()}", "frontmatter needs `localization: fixed | variable`"
        if rel.parts[0] == "characters" and not meta.get("age"):
            yield f"no-age:{rel.as_posix()}", "frontmatter needs `age`; romance is for adults only"


def optional_ids(path: Path, name: str) -> dict:
    return _ids(path, name) if path.is_file() else {}


def resolve_book(root: Path, book: int | None) -> Path:
    books = sorted(p for p in (root / "books").glob("[0-9][0-9]") if p.is_dir())
    if book is not None:
        path = root / "books" / f"{book:02d}"
        if not path.is_dir():
            raise PlanError(f"no such book: {path}")
        return path
    if len(books) != 1:
        raise PlanError("name the book with --book N" if books else "no books/ yet: run `plan.py init`")
    return books[0]


def cmd_check(args) -> int:
    root = Path.cwd()
    cfg = read_series(root)
    plan = resolve_book(root, args.book) / "plan"
    chapters = read_chapters(plan / "chapters.md")
    promises, lines = _ids(plan / "promises.md", "promise"), _ids(plan / "lines.md", "line")
    if not promises or not lines:
        raise PlanError("promises.md and lines.md need at least one row each")
    s_promises = optional_ids(root / "series/promises.md", "promise")
    s_lines = optional_ids(root / "series/lines.md", "line")
    for a, b in ((promises, s_promises), (lines, s_lines)):
        if a.keys() & b.keys():
            raise PlanError(f"defined both in the book and the series: {', '.join(sorted(a.keys() & b.keys()))}")
    scenes = read_scenes(plan / "scenes")
    try:
        library = resolve_library(args.library, root, os.environ) if scenes else None
    except LibraryNotFound as e:
        print(f"library: {e}", file=sys.stderr)
        library = None

    findings = [
        *check_book(chapters, promises, lines, s_promises, s_lines, cfg),
        *check_scenes(scenes, chapters, set(lines) | set(s_lines), library, cfg, root),
        *check_bible(root),
    ]
    choices = {}
    if (plan / "choices.md").is_file():
        choices = {r["key"].strip("`"): r["reason"] for r in read_table(plan / "choices.md", ("key", "reason"))}
    keys = {k for k, _ in findings}
    open_ = [(k, m) for k, m in findings if is_none(choices.get(k, ""))]
    open_ += [(f"stale-choice:{k}", "choices.md accepts a finding that no longer exists") for k in choices if k not in keys]
    for key, message in open_:
        print(f"{key}  {message}")
    uncovered: dict[str, list[str]] = {}
    for s in scenes:
        if is_none(s.get("Card", "")):
            uncovered.setdefault(s.get("Type", "?"), []).append(s["id"])
    for kind, ids in uncovered.items():  # allowed, so a note and not a finding
        print(f"note: no card for {kind}: {', '.join(ids)}")
    print(f"chapters={len(chapters)} scenes={len(scenes)} open={len(open_)} accepted={len(findings) - sum(k in keys for k, _ in open_)}")
    return 1 if open_ else 0


def cmd_init(args) -> int:
    root = Path.cwd()
    book = root / "books" / f"{args.book:02d}"
    if book.exists():
        raise PlanError(f"{book.relative_to(root)} already exists; nothing written")
    if args.book > 1 and not (root / "SERIES.md").is_file():
        raise PlanError("no SERIES.md here: start with book 1, or run from the series root")
    title = args.title.replace('"', "'")
    files = {
        "SERIES.md": f'---\ntitle: "{title}"\nbook_language: {args.language}\npatterns_library: {args.library}\n'
                     f"patterns: []\ndefault_patterns:\n---\n\n# {title}\n",
        "series/promises.md": "# Series promises\n\n" + PROMISES,
        "series/lines.md": "# Series lines\n\n" + LINES,
        "series/SERIES_ARC.md": "# Series arc\n\n| book | start state | end state |\n|---|---|---|\n",
    }
    for name, body in (
        ("promises", "# Promises\n\n" + PROMISES),
        ("lines", "# Lines\n\n" + LINES),
        ("chapters", "# Chapters\n\n" + CHAPTERS),
        ("choices", "# Choices\n\nDeliberate breaks of a plan check.\n\n| key | reason |\n|---|---|\n"),
    ):
        files[f"books/{args.book:02d}/plan/{name}.md"] = body
    for folder in ("bible/characters", "bible/drafted", f"books/{args.book:02d}/plan/scenes", f"books/{args.book:02d}/drafts"):
        files[f"{folder}/.gitkeep"] = ""
    for rel, body in files.items():
        path = root / rel
        if path.exists():
            print(f"kept     {rel}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        print(f"created  {rel}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="scaffold a series, or add a book to it")
    p.add_argument("--title", required=True, help="the series title, working or final")
    p.add_argument("--language", default="ru")
    p.add_argument("--library", default="~/dev/novel-patterns")
    p.add_argument("--book", type=int, default=1)
    p.set_defaults(run=cmd_init)
    p = sub.add_parser("check", help="run every countable check over a book's plan")
    p.add_argument("--book", type=int)
    p.add_argument("--library")
    p.set_defaults(run=cmd_check)
    args = ap.parse_args(argv)
    try:
        return args.run(args)
    except PlanError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
