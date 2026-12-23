#!/usr/bin/env python3
"""One release: a chapter in every edition, each on its site, at one moment — standard library only.

    release.py init   [--book N]                                # publish/SITES.md to fill in
    release.py status [--book N]                                # every chapter × edition, next chapter, buffer
    release.py gate   --chapter N [--without fr]                # may this chapter go out? prints BLOCKED lines
    release.py export --chapter N [--without fr]                # publish/out/<lang>/chNN.html, .txt, .json
    release.py verify --chapter N --lang en --against FILE [--allow-typography]   # text read back from the site
    release.py slot   [--count 5]                               # next moments of the schedule
    release.py record --chapter N --lang en --url U --at UTC|now [--late]
    release.py move   --chapter N --lang en --at UTC            # after its timer was moved on the site
    release.py errata --chapter N --lang en                     # live text: typos only

Nothing here talks to a site. LEDGER.md has one row per chapter × edition × upload, and
`publish/sent/` keeps the exact text sent. A chapter is *queued* until its moment, then *live*.
Moments are UTC: 2027-01-08T16:00Z. Exit 0 = fine, 1 = findings, 2 = refused or cannot run.
Run from the series root (CONVENTIONS.md §8).
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import difflib
import hashlib
import html
import io
import json
import re
import shutil
import sys
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter import ESCAPE_RE, front_value, parse_chapter, plain  # noqa: E402
from draft import chapter_file  # noqa: E402
from edition import Edition, cmd_check, editions  # noqa: E402
from patterns import read_frontmatter  # noqa: E402
from plan import PlanError, is_none, read_series, read_table, resolve_book  # noqa: E402

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
BREAK = "* * *"
LEDGER = """# Ledger

One row per upload, written by release.py. A new version of the same chapter is a new row.

| ch | edition | site | version | at | url |
|---|---|---|---|---|---|
"""
SITES = """---
days: mon-fri            # or every_days: 2
time: "19:00"
tz: Europe/Moscow        # one moment for every edition; this zone only says when it is
---
# Sites

`work`: the address of the book's page for its author. `chapter title`: `{{n}}` and `{{title}}` are filled in.
`ai label`: what is set on the site to say how the text was made, or why nothing is.

| edition | site | work | chapter title | ai label |
|---|---|---|---|---|
{rows}
"""


class Book:
    def __init__(self, book: int | None):
        self.root = Path.cwd()
        self.dir = resolve_book(self.root, book)
        self.pub = self.dir / "publish"
        self.home_lang = str(read_series(self.root).get("book_language") or "ru")
        self.langs = [self.home_lang, *editions(self.root)]

    def setup(self) -> tuple[dict, dict[str, dict]]:
        path = self.pub / "SITES.md"
        if not path.is_file():
            raise PlanError(f"missing {path.relative_to(self.root)}: run release.py init")
        meta, _ = read_frontmatter(path.read_text(encoding="utf-8"))
        sites = {r["edition"]: r for r in read_table(path, ("edition", "site", "work", "chapter title", "ai label"))}
        unknown = set(sites) - set(self.langs)
        if unknown:
            raise PlanError(f"SITES.md: no such edition: {', '.join(sorted(unknown))}")
        return meta, sites

    def chapters(self) -> list[int]:
        return [int(m[1]) for p in sorted((self.dir / "drafts").glob("ch*.md")) if (m := re.match(r"ch(\d+)-", p.name))]

    def text(self, lang: str, ch: int) -> Path:
        if lang == self.home_lang:
            return chapter_file(self.dir, ch)
        return Edition(self.root, lang, ch, int(self.dir.name)).path

    def rows(self) -> list[dict]:
        path = self.pub / "LEDGER.md"
        return read_table(path, ("ch", "edition", "version", "at", "url")) if path.is_file() else []

    def last(self, lang: str, ch: int, rows: list[dict] | None = None) -> dict | None:
        found = [r for r in (self.rows() if rows is None else rows) if r["edition"] == lang and int(r["ch"]) == ch]
        return max(found, key=lambda r: int(r["version"])) if found else None

    def sent(self, lang: str, ch: int, version: int) -> Path:
        return self.pub / "sent" / lang / f"ch{ch:02d}-v{version}.md"

    def drifted(self, lang: str, ch: int, row: dict) -> bool:
        path, sent = self.text(lang, ch), self.sent(lang, ch, int(row["version"]))
        if not path.is_file() or not sent.is_file():
            return True
        return lines_of(path) != lines_of(sent) or name_of(path) != name_of(sent)

    def write(self, rows: list[dict]) -> None:
        self.pub.mkdir(exist_ok=True)
        body = "".join(f"| {r['ch']} | {r['edition']} | {r['site']} | {r['version']} | {r['at']} | {r['url']} |\n"
                       for r in rows)
        (self.pub / "LEDGER.md").write_text(LEDGER + body, encoding="utf-8")


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def moment(text: str) -> dt.datetime:
    try:
        value = dt.datetime.strptime(text, "%Y-%m-%dT%H:%MZ")
    except ValueError:
        raise PlanError(f"expected a UTC moment like 2027-01-08T16:00Z, found '{text}'") from None
    return value.replace(tzinfo=dt.timezone.utc)


def stamp(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def queued(row: dict) -> bool:
    return moment(row["at"]) > now()


def name_of(path: Path) -> str:
    doc = parse_chapter(path)
    return front_value(doc["front"], "title") or doc["heading"]


def lines_of(path: Path) -> list[str]:
    """What a reader sees, a paragraph per line. Pictures are listed in the sidecar, not here."""
    return [plain(b[1]) if b[0] == "p" else BREAK for b in parse_chapter(path)["blocks"] if b[0] != "image"]


def inline(text: str) -> str:
    text = ESCAPE_RE.sub(lambda m: f"\0{ord(m[1])}\0", text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(\S.*?\S|\S)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(\S.*?\S|\S)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\0(\d+)\0", lambda m: html.escape(chr(int(m[1])), quote=False), text)


def to_html(path: Path) -> str:
    out = []
    for b in parse_chapter(path)["blocks"]:
        if b[0] == "p":
            out.append(f"<p>{inline(b[1])}</p>")
        elif b[0] == "break":
            out.append(f'<p style="text-align: center;">{BREAK}</p>')
        else:
            src = b[1] if "://" in b[1] else Path(b[1]).resolve().as_uri()
            out.append(f'<p style="text-align: center;"><img src="{html.escape(src)}" alt="{html.escape(b[2])}"></p>')
    return "\n".join(out) + "\n"


def lines_from(raw: str) -> list[str]:
    """Text of a page or of a plain file, in the same shape as lines_of."""
    if re.search(r"<(p|div|br)\b", raw, re.I):
        raw = re.sub(r"\s*\n\s*", " ", raw)
        raw = re.sub(r"<br\s*/?>|</(p|div|h\d)>", "\n", raw, flags=re.I)
        raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
    return [line for line in (re.sub(r"\s+", " ", x).strip() for x in raw.splitlines()) if line]


def cmd_init(b: Book, a) -> int:
    path = b.pub / "SITES.md"
    if path.exists():
        raise PlanError(f"{path.relative_to(b.root)} exists")
    b.pub.mkdir(exist_ok=True)
    path.write_text(SITES.format(rows="\n".join(f"| {lang} | — | — | {{n}}. {{title}} | — |" for lang in b.langs)),
                    encoding="utf-8")
    print(f"wrote {path.relative_to(b.root)}")
    return 0


def weekdays(text: str) -> list[int]:
    out = set()
    for part in text.lower().split(","):
        first, _, last = part.strip().partition("-")
        if first not in DAYS or (last and last not in DAYS):
            raise PlanError(f"SITES.md days: expected mon-fri or mon,wed,fri, found '{text}'")
        i, j = DAYS.index(first), DAYS.index(last or first)
        out.update(range(i, j + 1) if i <= j else [*range(i, 7), *range(j + 1)])
    return sorted(out)


def rhythm(meta: dict) -> tuple[list[int] | None, int]:
    if meta.get("every_days"):
        if not str(meta["every_days"]).isdigit() or int(meta["every_days"]) < 1:
            raise PlanError("SITES.md: every_days must be a whole number")
        return None, int(meta["every_days"])
    return weekdays(str(meta.get("days") or "mon-sun")), 1


def slots(b: Book, meta: dict, count: int) -> list[dt.datetime]:
    """The next free moments: after the last chapter on the ledger and never in the past."""
    try:
        zone = ZoneInfo(str(meta.get("tz") or "UTC"))
        hour, minute = (int(x) for x in str(meta.get("time") or "19:00").split(":"))
        clock = dt.time(hour, minute, tzinfo=zone)
    except (ZoneInfoNotFoundError, ValueError) as e:
        raise PlanError(f"SITES.md: time or tz cannot be read ({e})") from None
    days, step = rhythm(meta)
    release: dict[str, dt.datetime] = {}  # a late edition does not shift the rhythm
    for r in b.rows():
        release[r["ch"]] = min(moment(r["at"]), release.get(r["ch"], moment(r["at"])))
    day = max(release.values()).astimezone(zone).date() + dt.timedelta(days=step) if release else now().astimezone(zone).date()
    out = []
    while len(out) < count:
        at = dt.datetime.combine(day, clock)
        if (days is None or day.weekday() in days) and at > now() + dt.timedelta(hours=1):
            out.append(at)
            day += dt.timedelta(days=step)
        else:
            day += dt.timedelta(days=1)
    return out


def cmd_slot(b: Book, a) -> int:
    for at in slots(b, b.setup()[0], a.count):
        print(f"{stamp(at)}  {DAYS[at.weekday()]} {at:%Y-%m-%d %H:%M} {at.tzinfo}")
    return 0


def cmd_status(b: Book, a) -> int:
    meta, sites = b.setup()
    rows, chapters = b.rows(), b.chapters()
    langs = [x for x in b.langs if x in sites]
    heads = " | ".join(f"{x} ({sites[x]['site']})" for x in langs)
    print(f"| ch | {heads} |\n|{'---|' * (len(langs) + 1)}")
    problems, waiting, ready, following = [], 0, 0, None
    for ch in chapters:
        cells, missing = [], []
        for lang in langs:
            row = b.last(lang, ch, rows)
            if not row:
                cells.append("—")
                missing.append(lang)
                continue
            state = "queued" if queued(row) else "live"
            if b.drifted(lang, ch, row):
                state += " CHANGED"
                problems.append(f"ch{ch:02d} {lang}: the text changed after it was sent; "
                                + ("upload it again" if queued(row) else "run errata, or restore it"))
            cells.append(f"{state} {row['at']}")
        print(f"| {ch} | {' | '.join(cells)} |")
        waiting += any(queued(row) for lang in langs if (row := b.last(lang, ch, rows)))
        if 0 < len(missing) < len(langs):
            problems.append(f"ch{ch:02d}: release incomplete, not sent: {', '.join(missing)}")
        elif missing:
            ready += not blockers(b, sites, ch, [], alone=True)
        if missing:
            following = following or ch
    days, step = rhythm(meta)
    per_week = len(days) if days else 7 / step
    print(f"next={f'ch{following:02d}' if following else 'none'} queued={waiting} ready={ready} "
          f"buffer_weeks={(waiting + ready) / per_week:.1f}")
    for p in problems:
        print(f"PROBLEM  {p}")
    return 1 if problems else 0


def picture_owed(b: Book, ch: int) -> bool:
    """`pictures: every` in SERIES.md, or a `picture` cell in the chapter's row."""
    if read_series(b.root).get("pictures") == "every":
        return True
    path = b.dir / "plan/chapters.md"
    rows = read_table(path, ("ch",)) if path.is_file() else []
    return any(r["ch"] == str(ch) and not is_none(r.get("picture", "")) for r in rows)


def blockers(b: Book, sites: dict, ch: int, without: list[str], alone: bool = False) -> list[str]:
    """Why this chapter may not go out. `alone` leaves out the earlier chapters."""
    out, rows = [], b.rows()
    source = parse_chapter(chapter_file(b.dir, ch))
    if front_value(source["front"], "status") != "final":
        out.append("the chapter is not final: reconcile")
    planned = front_value(source["front"], "chapter")
    if planned and planned.lstrip("0") != str(ch):
        out.append(f"the file is ch{ch:02d}, its frontmatter says chapter {planned}")
    if picture_owed(b, ch) and not any(x[0] == "image" for x in source["blocks"]):
        out.append("the plan gives this chapter a picture and it has none: illustrate")
    earlier = [] if alone else range(1, ch)
    out += [f"there is no ch{c:02d}: chapters go in order" for c in earlier if c not in b.chapters()]
    for lang in (x for x in b.langs if x not in without):
        site = sites.get(lang)
        if not site:
            out.append(f"{lang}: no row in SITES.md")
            continue
        out += [f"{lang}: `{key}` is empty in SITES.md" for key in ("site", "work", "ai label") if is_none(site[key])]
        for c in (c for c in earlier if c in b.chapters()):
            row = b.last(lang, c, rows)
            if not row:
                out.append(f"{lang}: ch{c:02d} has not gone out")
            elif b.drifted(lang, c, row):
                out.append(f"{lang}: ch{c:02d} changed after it was sent")
        path = b.text(lang, ch)
        if not path.is_file():
            out.append(f"{lang}: no edition of this chapter: localize")
            continue
        if not name_of(path):
            out.append(f"{lang}: the chapter has no title")
        out += [f"{lang}: missing picture {x[1]}" for x in parse_chapter(path)["blocks"]
                if x[0] == "image" and "://" not in x[1] and not Path(x[1]).is_file()]
        if lang != b.home_lang:
            e = Edition(b.root, lang, ch, int(b.dir.name))
            if not e.frozen.is_file() or e.blocks(e.frozen) != e.blocks(e.source) \
                    or parse_chapter(e.frozen)["heading"] != source["heading"]:
                out.append(f"{lang}: the edition is behind the chapter: localize")
                continue
            with contextlib.redirect_stdout(io.StringIO()) as said:
                failed = cmd_check(e, None)
            if failed:
                out.append(f"{lang}: edition.py check has errors ({said.getvalue().strip().splitlines()[-1]})")
    return out


def cmd_gate(b: Book, a) -> int:
    blocked = blockers(b, b.setup()[1], a.chapter, a.without)
    for reason in blocked:
        print(f"BLOCKED: {reason}")
    print(f"editions={len(b.langs) - len(a.without)} blocked={len(blocked)}")
    return 1 if blocked else 0


def cmd_export(b: Book, a) -> int:
    _, sites = b.setup()
    failed = 0
    if cmd_gate(b, a):
        raise PlanError("the gate is blocked, nothing was exported")
    for lang in (x for x in b.langs if x not in a.without):
        site, path = sites[lang], b.text(lang, a.chapter)
        folder = b.pub / "out" / lang
        folder.mkdir(parents=True, exist_ok=True)
        page, lines = to_html(path), lines_of(path)
        images, after = [], 0
        for block in parse_chapter(path)["blocks"]:
            if block[0] == "image":
                images.append({"file": block[1], "alt": block[2], "after_paragraph": after})
            else:
                after += 1
        title = site["chapter title"].replace("{n}", str(a.chapter)).replace("{title}", name_of(path))
        stem = folder / f"ch{a.chapter:02d}"
        stem.with_suffix(".html").write_text(page, encoding="utf-8")
        stem.with_suffix(".txt").write_text("\n\n".join(lines) + "\n", encoding="utf-8")
        stem.with_suffix(".json").write_text(json.dumps(
            {"title": title, "site": site["site"], "work": site["work"], "paragraphs": len(lines),
             "characters": sum(map(len, lines)), "images": images}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        same = lines_from(page) == lines
        failed += not same
        print(f"{lang}: {stem.relative_to(b.root)}.html «{title}» paragraphs={len(lines)} images={len(images)} "
              f"round-trip={'identical' if same else 'DIFFERS'}")
    return 1 if failed else 0


def typeset(line: str) -> str:
    """Without what a site's typography may change."""
    line = re.sub("[«»„“”‟\"‘’‚']", "'", line.replace("…", "..."))
    return re.sub(r"\s+", " ", re.sub("[‐‑‒–—−]", "-", line))


def digest(path: Path) -> str:
    return hashlib.sha256("\n".join([name_of(path), *lines_of(path)]).encode()).hexdigest()


def proof(b: Book, lang: str, ch: int) -> Path:
    return b.pub / "out" / lang / f"ch{ch:02d}.verified"


def cmd_verify(b: Book, a) -> int:
    if not a.against.is_file():
        raise PlanError(f"no such file: {a.against}")
    path = b.text(a.lang, a.chapter)
    ours, theirs = lines_of(path), lines_from(a.against.read_text(encoding="utf-8"))
    same = [typeset(x) for x in ours] == [typeset(x) for x in theirs]
    if ours == theirs or (same and a.allow_typography):
        proof(b, a.lang, a.chapter).parent.mkdir(parents=True, exist_ok=True)
        proof(b, a.lang, a.chapter).write_text(digest(path), encoding="utf-8")
        print(f"{'identical' if ours == theirs else 'same words, other dashes or quotes'}: "
              f"paragraphs={len(ours)} characters={sum(map(len, ours))}")
        return 0
    print("\n".join(list(difflib.unified_diff(ours, theirs, "ours", "site", n=0, lineterm=""))[:60]))
    print(f"DIFFERS: ours {len(ours)} paragraphs, site {len(theirs)}"
          + ("; only dashes, quotes or dots" if same else ""))
    return 1


def cmd_record(b: Book, a) -> int:
    _, sites = b.setup()
    if a.lang not in sites:
        raise PlanError(f"{a.lang} has no row in SITES.md")
    rows, path = b.rows(), b.text(a.lang, a.chapter)
    if not path.is_file():
        raise PlanError(f"no text of ch{a.chapter:02d} in {a.lang}")
    if re.search(r"[|\s]", a.url):
        raise PlanError("the url has a space or a bar in it")
    if a.url == sites[a.lang]["work"]:
        raise PlanError("that is the book's address; the ledger needs the chapter's own")
    seen = proof(b, a.lang, a.chapter)
    if not seen.is_file() or seen.read_text(encoding="utf-8") != digest(path):
        raise PlanError("this text was not verified against the site: run verify")
    last = b.last(a.lang, a.chapter, rows)
    if last:
        if not b.drifted(a.lang, a.chapter, last):
            raise PlanError(f"nothing changed since version {last['version']}")
        if a.at and a.at != last["at"]:
            raise PlanError(f"a new version keeps its moment, {last['at']}; use move")
        at = last["at"]
    else:
        early = [c for c in b.chapters() if c < a.chapter and not b.last(a.lang, c, rows)]
        if early:
            raise PlanError(f"ch{early[0]:02d} has not gone out in {a.lang}: chapters go in order")
        if not a.at:
            raise PlanError("say the moment: --at <UTC>, or --at now if it is already public")
        at = stamp(now() if a.at == "now" else moment(a.at))
        others = {r["at"] for r in rows if int(r["ch"]) == a.chapter and r["edition"] != a.lang}
        if others and at not in others and not a.late:
            raise PlanError(f"the other editions go out at {', '.join(sorted(others))}; --late if this one could not")
    version = int(last["version"]) + 1 if last else 1
    sent = b.sent(a.lang, a.chapter, version)
    sent.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, sent)
    rows.append({"ch": f"{a.chapter:02d}", "edition": a.lang, "site": sites[a.lang]["site"], "version": str(version),
                 "at": at, "url": a.url})
    b.write(rows)
    left = [x for x in sites if not b.last(x, a.chapter, rows)]
    print(f"recorded ch{a.chapter:02d} {a.lang} v{version} {at}; "
          + (f"still to send: {', '.join(left)}" if left else "release complete"))
    return 0


def cmd_move(b: Book, a) -> int:
    rows, at = b.rows(), stamp(moment(a.at))
    mine = [r for r in rows if r["edition"] == a.lang and int(r["ch"]) == a.chapter]
    if not mine:
        raise PlanError(f"ch{a.chapter:02d} {a.lang} is not on the ledger")
    if not queued(mine[-1]) or moment(at) <= now():
        raise PlanError("only a chapter still waiting can move, and only to a moment still ahead")
    old = mine[-1]["at"]
    for r in mine:
        r["at"] = at
    b.write(rows)
    print(f"moved ch{a.chapter:02d} {a.lang}: {old} → {at}")
    return 0


def typo(a: list[str], b: list[str]) -> bool:
    """One misspelt word, punctuation, or a word split or joined."""
    wa, wb = ([t for t in x if t[0].isalnum()] for x in (a, b))
    if not wa and not wb:
        return len(a) + len(b) <= 3
    if "".join(wa).lower() == "".join(wb).lower():
        return True
    if len(wa) != 1 or len(wb) != 1 or any(c.isdigit() for c in wa[0] + wb[0]):
        return False
    x, y = wa[0].lower(), wb[0].lower()
    return abs(len(x) - len(y)) <= 2 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.6


def cmd_errata(b: Book, a) -> int:
    row = b.last(a.lang, a.chapter)
    if not row:
        raise PlanError(f"ch{a.chapter:02d} {a.lang} is not on the ledger")
    sent = b.sent(a.lang, a.chapter, int(row["version"]))
    if not sent.is_file():
        raise PlanError(f"missing {sent.relative_to(b.root)}")
    path = b.text(a.lang, a.chapter)
    old, new = lines_of(sent), lines_of(path)
    if queued(row):
        print(f"queued for {row['at']}: nobody has read it, any change may go")
    big = 0
    if len(old) != len(new):
        print(f"REWRITE  paragraphs {len(old)} → {len(new)}")
        big += 1
    else:
        for n, (x, y) in enumerate(zip([name_of(sent), *old], [name_of(path), *new])):
            tx, ty = (re.findall(r"\w+|[^\w\s]", t) for t in (x, y))
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tx, ty, autojunk=False).get_opcodes():
                if op != "equal":
                    small = typo(tx[i1:i2], ty[j1:j2])
                    big += not small
                    print(f"{'typo' if small else 'REWRITE'}  {n or 'title'}: «{' '.join(tx[i1:i2])}» → «{' '.join(ty[j1:j2])}»")
    return 1 if big and not queued(row) else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    commands = {"init": cmd_init, "status": cmd_status, "slot": cmd_slot, "gate": cmd_gate, "export": cmd_export,
                "verify": cmd_verify, "record": cmd_record, "move": cmd_move, "errata": cmd_errata}
    for name, run in commands.items():
        p = sub.add_parser(name)
        p.add_argument("--book", type=int)
        p.set_defaults(run=run)
        if name == "slot":
            p.add_argument("--count", type=int, default=1)
        if name not in ("init", "status", "slot"):
            p.add_argument("--chapter", type=int, required=True)
        if name in ("verify", "record", "move", "errata"):
            p.add_argument("--lang", required=True)
        if name in ("gate", "export"):
            p.add_argument("--without", action="append", default=[], metavar="LANG")
        if name == "verify":
            p.add_argument("--against", type=Path, required=True)
            p.add_argument("--allow-typography", action="store_true")
        if name in ("record", "move"):
            p.add_argument("--at", required=name == "move")
        if name == "record":
            p.add_argument("--url", required=True)
            p.add_argument("--late", action="store_true")
    a = ap.parse_args(argv)
    try:
        return a.run(Book(a.book), a)
    except PlanError as err:
        print(f"refused: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
