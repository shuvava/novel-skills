import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from plan import read_series  # noqa: E402

LIB = ROOT / "tests/fixtures/library"
CARD = "romance/touch-not-taken-back"


def chapters(n, **cells):
    """n quiet, valid chapters; cells like `c3={"tension": 1}` override one row."""
    out = ["| ch | title | pov | event | change | lines | promises | tension | ending |", "|---|" + "---|" * 8]
    for i in range(1, n + 1):
        row = {"title": "t", "pov": "Anna", "event": "e", "change": "c", "lines": "main",
               "promises": "P1=paid" if i == n else "P1", "tension": 4, "ending": "closed"}
        row.update(cells.get(f"c{i}", {}))
        out.append(f"| {i} | " + " | ".join(str(v) for v in row.values()) + " |")
    return "\n".join(out) + "\n"


def scene(sid="ch01.1", **fields):
    base = {"POV": "Anna", "Goal": "g", "Conflict": "c", "Outcome": "o", "Value": "alone → trusted",
            "Point": "p", "Lines": "main", "Type": "romance", "Card": CARD, "Partner acts": "Mark stays", "Present": "Anna, Mark"}
    base.update({k.replace("_", " "): v for k, v in fields.items()})
    return f"### {sid} — title\n" + "".join(f"- **{k}:** {v}\n" for k, v in base.items()) + "\n"


class PlanTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.run_plan("init", "--title", "Test", "--library", str(LIB))
        self.plan = self.root / "books/01/plan"
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace("patterns: []", f"patterns: [{CARD}]"))
        self.add("promises.md", "| P1 | p | s | end |\n")
        self.add("lines.md", "| main | m | main | a | b |\n")
        self.write("chapters.md", chapters(3))
        for name in ("Anna", "Mark"):
            (self.root / f"bible/characters/{name.lower()}.md").write_text(
                f"---\nname: {name}\nlocalization: variable\nage: 30\n---\n\n## Want\n{name} wants a boat.\n")

    def run_plan(self, *args):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/plan.py"), *args], cwd=self.root,
                           capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
        self.assertNotIn("Traceback", r.stderr)
        return r

    def write(self, name, text):
        (self.plan / name).write_text(text, encoding="utf-8")

    def add(self, name, text):
        path = self.plan / name
        path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")

    def keys(self, code=1):
        r = self.run_plan("check")
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return [line.split("  ")[0] for line in r.stdout.splitlines()[:-1] if not line.startswith("note:")]

    def scenes(self, *blocks):
        self.write("scenes/arc-01.md", "# Arc 1\n\n" + "".join(blocks))


class InitTest(PlanTest):
    def test_never_overwrites(self):
        before = (self.plan / "chapters.md").read_text()
        r = self.run_plan("init", "--title", "Other")
        self.assertEqual(r.returncode, 2)
        self.assertEqual((self.plan / "chapters.md").read_text(), before)

    def test_second_book_keeps_the_series(self):
        before = (self.root / "SERIES.md").read_text()
        self.assertEqual(self.run_plan("init", "--title", "Other", "--book", "2").returncode, 0)
        self.assertEqual((self.root / "SERIES.md").read_text(), before)
        self.assertTrue((self.root / "books/02/plan/chapters.md").is_file())
        self.assertIn("--book", self.run_plan("check").stderr)

    def test_fresh_scaffold_is_not_clean(self):
        self.run_plan("init", "--title", "Other", "--book", "2")
        r = self.run_plan("check", "--book", "2")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no chapters yet", r.stderr)


class BookChecks(PlanTest):
    def test_clean(self):
        self.assertEqual(self.keys(0), [])

    def test_promise_gap_and_limit(self):
        quiet = {f"c{i}": {"promises": "-"} for i in range(2, 9)}
        self.write("chapters.md", chapters(9, **quiet))
        self.assertEqual(self.keys(0), [])  # 1 → 9 is 8 chapters: at the limit
        self.write("chapters.md", chapters(10, **quiet, c9={"promises": "-"}))
        self.assertEqual(self.keys(), ["promise-gap:P1:ch01-ch10"])

    def test_promise_unpaid(self):
        self.write("chapters.md", chapters(2, c2={"promises": "P1"}))
        self.assertEqual(self.keys(), ["promise-unpaid:P1"])

    def test_line_silence_until_closed(self):
        self.add("lines.md", "| love | l | romance | a | b |\n")
        self.write("chapters.md", chapters(8, c1={"lines": "main, love"}))
        self.assertEqual(self.keys(), ["line-silence:love:ch02-ch08"])
        self.write("chapters.md", chapters(8, c1={"lines": "main, love=closed"}))
        self.assertEqual(self.keys(0), [])

    def test_nothing_moves_after_its_end(self):
        self.write("chapters.md", chapters(4, c2={"lines": "main=closed", "promises": "P1=paid"}, c4={"lines": "main", "promises": "P1"}, c3={"promises": "-", "lines": "-"}))
        self.assertEqual(self.keys(), ["moved-after-end:P1:ch04", "moved-after-end:main:ch04"])

    def test_promise_paid_late(self):
        self.write("promises.md", "| id | promise | payoff by |\n|---|---|---|\n| P1 | p | гл. 2 |\n")
        self.assertEqual(self.keys(), ["promise-late:P1"])

    def test_flat_stretch(self):
        self.write("chapters.md", chapters(6, **{f"c{i}": {"tension": 2} for i in range(1, 6)}))
        self.assertEqual(self.keys(), ["flat-stretch:ch01-ch05"])
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace("title:", "flat_gap: 5\ntitle:"))
        self.assertEqual(self.keys(0), [])

    def test_undefined_and_unused_ids(self):
        self.add("lines.md", "| love | l | romance | a | b |\n")
        self.write("chapters.md", chapters(2, c1={"promises": "P1, P9"}))
        self.assertEqual(self.keys(), ["unknown-promise:P9:ch01", "line-missing:love"])

    def test_series_promise_moves_in_every_book(self):
        path = self.root / "series/promises.md"
        path.write_text(path.read_text() + "| S1 | s | x | book 3 |\n")
        self.assertEqual(self.keys(), ["series-promise-idle:S1"])
        self.write("chapters.md", chapters(3, c2={"promises": "P1, S1"}))
        self.assertEqual(self.keys(0), [])

    def test_choices_accept_and_go_stale(self):
        self.write("chapters.md", chapters(2, c2={"promises": "P1"}))
        self.add("choices.md", "| `promise-unpaid:P1` | kept for book 2 |\n")
        self.assertEqual(self.keys(0), [])
        self.write("chapters.md", chapters(2))
        self.assertEqual(self.keys(), ["stale-choice:promise-unpaid:P1"])

    def test_malformed_rows_are_named(self):
        for text, says in (
            (chapters(2) + "| 3 | short |\n", "2 cells"),
            (chapters(2, c2={"tension": "high"}), "tension must be 1-5"),
            (chapters(3).replace("| 3 | t", "| 2 | t"), "expected chapter 3"),
            (chapters(2, c1={"promises": "P1=closed"}), "use =paid"),
            (chapters(2, c1={"lines": "main=paid"}), "use =closed"),
            ("nothing here\n", "no table"),
        ):
            with self.subTest(says):
                self.write("chapters.md", text)
                r = self.run_plan("check")
                self.assertEqual(r.returncode, 2)
                self.assertIn(says, r.stderr)

    def test_character_needs_an_age(self):
        (self.root / "bible/characters/anna.md").write_text("---\nname: Anna\nlocalization: variable\n---\n")
        self.assertEqual(self.keys(), ["no-age:characters/anna.md"])

    def test_bible_pages_say_what_may_be_localized(self):
        (self.root / "bible/world.md").write_text("---\nlocalization: fixed\n---\n")
        (self.root / "bible/food.md").write_text("# Food\n")
        (self.root / "bible/drafted/new.md").write_text("# New\n")
        self.assertEqual(self.keys(), ["no-localization:food.md"])


class SceneChecks(PlanTest):
    def test_clean(self):
        self.scenes(*(scene(f"ch0{i}.1", New="n") for i in (1, 2, 3)))
        self.assertEqual(self.keys(0), [])

    def test_dead_scene(self):
        self.scenes(scene(Value="calm → calm"), scene("ch02.1", Value="calm", New="n"))
        self.assertEqual(self.keys(), ["dead-scene:ch01.1", "dead-scene:ch02.1"])

    def test_action_needs_more_than_survival(self):
        for stake, found in (("выжить", True), ("—", True), ("the bridge her brother built", False)):
            with self.subTest(stake):
                self.scenes(scene(Type="fight", Stake=stake))
                self.assertEqual(self.keys(1 if found else 0), ["unstaked-action:ch01.1"] if found else [])

    def test_partner_must_act(self):
        self.scenes(scene(Partner_acts="-"))
        self.assertEqual(self.keys(), ["passive-partner:ch01.1"])

    def test_cards(self):
        self.scenes(scene(Card="fight/none-such"), scene("ch02.1", Card="lesson/none-such"))
        self.assertEqual(self.keys(), ["bad-card:fight/none-such:ch01.1", "bad-card:lesson/none-such:ch02.1"])

    def test_card_must_be_enabled(self):
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace(f"[{CARD}]", "[]"))
        self.scenes(scene())
        self.assertEqual(self.keys(), [f"bad-card:{CARD}:ch01.1"])
        s.write_text(s.read_text().replace("default_patterns:\n", f"default_patterns:\n  romance: {CARD}\n"))
        self.assertEqual(self.keys(0), [])

    def test_repeated_card_must_say_what_is_new(self):
        self.scenes(scene(), scene("ch02.1"))
        self.assertEqual(self.keys(), [f"repeated-card:{CARD}:ch02.1"])

    def test_no_card_is_a_note_not_a_finding(self):
        self.scenes(scene(Type="talk", Card="none"), scene("ch02.1", Type="talk", Card="none"))
        self.assertEqual(self.keys(0), [])
        self.assertIn("note: no card for talk: ch01.1, ch02.1", self.run_plan("check").stdout)

    def test_type_in_the_book_language_does_not_switch_checks_off(self):
        self.scenes(scene(Type="бой"))
        self.assertEqual(self.keys(), ["bad-type:ch01.1"])

    def test_citation_and_pov(self):
        (self.root / "bible/ferry.md").write_text("---\nlocalization: fixed\n---\n")
        self.scenes(scene(Depends_on="[bible: ferry.md#Цена], [bible: places/gone.md]"), scene("ch02.1", POV="Mark", New="n"))
        self.assertEqual(self.keys(), ["bad-citation:places/gone.md:ch01.1", "pov-mismatch:ch02.1"])

    def test_a_line_the_chapter_moves_needs_a_scene(self):
        self.add("lines.md", "| love | l | romance | a | b |\n")
        self.write("chapters.md", chapters(3, c1={"lines": "main, love"}))
        self.scenes(scene())
        self.assertEqual(self.keys(), ["line-without-scene:love:ch01"])

    def test_scene_and_chapter_agree(self):
        self.add("lines.md", "| love | l | romance | a | b |\n")
        self.write("chapters.md", chapters(3, c1={"lines": "main, love"}))
        self.scenes(scene("ch01.1", Lines="main, love"), scene("ch03.1", Lines="main, love", New="n"), scene("ch07.1", New="n"))
        self.assertEqual(self.keys(), ["line-mismatch:love:ch03.1", "orphan-scene:ch07.1", "no-scenes:ch02"])

    def test_everyone_present_has_a_page(self):
        self.scenes(scene(Present="Anna, Гордей"))
        self.assertEqual(self.keys(), ["no-page:Гордей"])

    def test_a_first_name_finds_the_page_unless_two_fit(self):
        page = self.root / "bible/characters/lun.md"
        page.write_text("---\nname: Агата Лунь\nlocalization: variable\nage: 29\n---\n")
        self.scenes(scene(Present="Агата"))
        self.assertEqual(self.keys(0), [])
        page.with_name("rog.md").write_text("---\nname: Агата Рог\nlocalization: variable\nage: 40\n---\n")
        self.assertEqual(self.keys(), ["no-page:Агата"])

    def test_duplicate_scene(self):
        self.scenes(scene(), scene())
        r = self.run_plan("check")
        self.assertEqual(r.returncode, 2)
        self.assertIn("appears twice", r.stderr)


class SeriesConfig(PlanTest):
    def test_default_patterns_map(self):
        (self.root / "SERIES.md").write_text(
            "---\npatterns: [a/b, c/d]\ndefault_patterns:   # by type\n  romance: a/b\n  humour: lesson/funny  # plain\n"
            "line_gap: 4\n---\n")
        cfg = read_series(self.root)
        self.assertEqual(cfg["default_patterns"], {"romance": "a/b", "humour": "lesson/funny"})
        self.assertEqual((cfg["patterns"], cfg["line_gap"], cfg["flat_gap"]), (["a/b", "c/d"], 4, 4))


if __name__ == "__main__":
    unittest.main()
