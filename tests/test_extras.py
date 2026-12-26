"""edits.py, bible.py and cover.py."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_draft import ChapterTest
from tests.test_plan import ROOT

PAGE = """---
tier: bible
type: character
name: Anna
localization: fixed
age: 30
---
## Archetypes
The guard; under it, the gambler.
## Want
A boat.
## Stakes
Her name.
## Mistakes
Bets when laughed at.
## Would never do
Lie.
## Voice
- asks: «Give me the rope»
- lies: «I was asleep»
- jokes: «Sink, then»
"""


class EditsTest(ChapterTest):
    def chapter(self, ch, old, new):
        d = self.root / "books/01/drafts"
        (d / "snapshots").mkdir(exist_ok=True)
        (d / f"snapshots/ch{ch:02d}-v0.md").write_text(old)
        for p in d.glob(f"ch{ch:02d}-*.md"):
            p.unlink()
        (d / f"ch{ch:02d}-x.md").write_text(new)

    def test_changes_and_words_that_keep_going(self):
        self.chapter(1, "# T\n\nHe was exactly there. She exactly knew.\n", "---\nstatus: final\n---\n# T\n\nHe was there. She knew.\n\n![a](b.png)\n")
        self.chapter(2, "# T\n\nIt was exactly noon. And this whole long sentence there went away exactly.\n", "# T\n\nIt was noon.\n")
        r = self.tool("edits")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("## b01/ch01: 2 of 8 words", r.stdout)
        self.assertIn("[−exactly there. She exactly−]{+there. She+}", r.stdout)
        self.assertIn("often removed: «exactly» 3 (b01/ch01 2, b01/ch02 1)", r.stdout)
        self.assertNotIn("b.png", r.stdout)

    def test_a_chapter_that_went_out_is_compared_as_sent(self):
        self.chapter(1, "# T\n\nOne two three.\n", "# T\n\nOne two four.\n")
        sent = self.root / "books/01/publish/sent/ru/ch01-v1.md"
        sent.parent.mkdir(parents=True)
        sent.write_text("# T\n\nOne two three.\n")
        self.assertIn("0 of 4 words (0%), 0 changes, against the text sent", self.tool("edits").stdout)

    def test_nothing_to_learn_from(self):
        r = self.tool("edits")
        self.assertEqual(r.returncode, 2)
        self.assertIn("nothing to learn from", r.stderr)


class BibleTest(ChapterTest):
    def setUp(self):
        super().setUp()
        for p in (self.root / "bible").rglob("*.md"):
            p.unlink()
        self.page = self.root / "bible/characters/anna.md"
        self.page.write_text(PAGE)
        snap = self.root / "books/01/drafts/snapshots"
        snap.mkdir()
        (snap / "ch01-v0.md").write_text("x")

    def keys(self):
        r = self.tool("bible")
        self.assertEqual(r.returncode, 1 if "findings=0" not in r.stdout else 0, r.stderr)
        return [line.split("  ")[0] for line in r.stdout.splitlines()[:-1]]

    def test_clean(self):
        self.assertEqual(self.keys(), [])

    def test_pages(self):
        self.page.write_text(PAGE.replace("Lie.", "не решено").replace("- jokes: «Sink, then»\n", "").replace("## Stakes\nHer name.\n", ""))
        (self.root / "bible/ferry.md").write_text(
            "---\ntier: bible\ntype: rule\n---\n## Does\nx [bible: characters/anna.md#Want] [draft: b01/ch01]\n## Costs\n\n## Cannot\n"
            "y [bible: gone.md] [draft: b01/ch09] [bible: characters/anna.md#Nope]\n")
        self.assertEqual(self.keys(), ["broken-citation:bible/ferry.md"] * 3 + [
            "empty:characters/anna.md#Stakes", "undecided:characters/anna.md#Would never do", "thin-voice:characters/anna.md",
            "rule-without-limits:ferry.md"])

    def test_chapters_nobody_closed(self):
        (self.root / "books/01/drafts/ch02-b.md").write_text("---\nstatus: final\n---\n# B\n\nText.\n")
        (self.root / "bible/drafted/b01-ch01.md").write_text("- a fact\n")
        self.assertEqual(self.keys(), ["not-final:b01/ch01", "no-continuity:b01/ch02", "no-snapshot:b01/ch02", "waiting:b01-ch01"])

    def test_ladder(self):
        (self.root / "series/SERIES_ARC.md").write_text(
            "| book | start state | end state |\n|---|---|---|\n| 1 | poor | rich |\n| 2 | — | poor |\n")
        self.assertEqual(self.keys(), ["no-start:2"])


@unittest.skipUnless(shutil.which("magick") or shutil.which("convert"), "needs ImageMagick")
class CoverTest(unittest.TestCase):
    def test_make_and_check(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "c/cover-r1.jpg"

            def cover(*args):
                return subprocess.run([sys.executable, str(ROOT / "scripts/cover.py"), *args], capture_output=True, text=True)
            args = ("make", "--author", "Анна", "--title", "Соль\\nи 5% @", "--line", "Книга 1", "--background", "#223344-#000000",
                    "--size", "300x450", "--out", str(out))
            r = cover(*args)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("300x450", r.stdout)
            self.assertEqual(cover(*args).returncode, 2)  # a round is never overwritten
            self.assertEqual(cover("check", str(out), "--min", "400x600").returncode, 1)
            self.assertEqual(cover("check", str(out) + "x").returncode, 2)


if __name__ == "__main__":
    unittest.main()
