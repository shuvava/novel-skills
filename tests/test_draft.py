import json
import subprocess
import sys
import unittest

from tests.test_plan import CARD, LIB, ROOT, PlanTest, scene


class ChapterTest(PlanTest):
    def setUp(self):
        super().setUp()
        self.scenes(scene(Present="Anna, Mark"), scene("ch02.1", New="n"))
        (self.root / "bible/style.md").write_text("---\nlocalization: fixed\n---\nFirst person, past.\n")
        self.draft = self.root / "books/01/drafts/ch01-start.md"
        self.draft.write_text("---\nstatus: draft\n---\n# One\n\nAnna tied the boat. Mark stayed on the pier.\n")

    def tool(self, name, *args):
        r = subprocess.run([sys.executable, str(ROOT / f"scripts/{name}.py"), *args], cwd=self.root,
                           capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
        self.assertNotIn("Traceback", r.stderr)
        return r


class BriefTest(ChapterTest):
    def test_brief_carries_the_card_and_the_people(self):
        r = self.tool("draft", "brief", "--chapter", "1")
        self.assertEqual(r.returncode, 0, r.stdout)
        for part in ("First person, past.", f"Card for ch01.1 — {CARD}", "## 5. Never", "Who: Anna", "Mark wants a boat", "ch02 «t»"):
            self.assertIn(part, r.stdout)
        self.assertNotIn("7. Anchors", r.stdout)  # anchors are for the author, a drafter copies them

    def test_lesson_is_printed_in_full(self):
        lib = self.root / "lib"
        (lib / "lessons").mkdir(parents=True)
        (lib / "cards").mkdir()
        (lib / "lessons/funny.md").write_text("Make the reader laugh aloud.\n")
        self.scenes(scene(Type="humour", Card="lesson/funny"))
        r = self.tool("draft", "brief", "--chapter", "1", "--library", str(lib))
        self.assertIn("Make the reader laugh aloud.", r.stdout)

    def test_blocked_when_something_is_missing(self):
        (self.root / "bible/style.md").unlink()
        (self.root / "bible/characters/mark.md").unlink()
        r = self.tool("draft", "brief", "--chapter", "1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("BLOCKED: no bible/style.md", r.stdout)
        self.assertIn("BLOCKED: Mark has no page", r.stdout)
        self.assertIn("BLOCKED: no scenes planned", self.tool("draft", "brief", "--chapter", "3").stdout)

    def test_spent_moves_and_old_facts_come_back(self):
        (self.root / "series/continuity.md").write_text(
            f"# Continuity\n\n## b01/ch01\nSummary one.\n- fact: the bridge is down\n- {CARD}: hands on the rope\n\n"
            "## b01/ch02\nSummary two.\n\n## b01/ch03\nSummary three.\n")
        out = self.tool("draft", "brief", "--chapter", "2").stdout
        self.assertIn("hands on the rope", out.split("Moves already spent")[1])
        self.assertIn("- b01/ch01: fact: the bridge is down", out)
        self.assertNotIn("Summary one.", out)

    def test_one_scene(self):
        out = self.tool("draft", "brief", "--chapter", "1", "--scene", "ch01.1").stdout
        self.assertNotIn("Chapter rows", out)
        self.assertIn("What this chapter does\n\ne → c", out)
        self.assertEqual(self.tool("draft", "brief", "--chapter", "1", "--scene", "ch01.9").returncode, 2)


class CheckTest(ChapterTest):
    def check(self, chapter="1"):
        return self.tool("draft", "check", "--chapter", chapter)

    def test_clean_lists_the_hard_rules(self):
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("problems=0", r.stdout)
        self.assertIn(f"- [{CARD}]", r.stdout)

    def test_length(self):
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace("title:", "chapter_words: 100-200\ntitle:"))
        self.assertIn("length  9 words", self.check().stdout)

    def test_copied_from_the_sample(self):
        sample = (LIB / "samples/sample-test-01.md").read_text().split("---", 2)[2]
        self.draft.write_text("# One\n\n" + " ".join(sample.split()[:14]) + "\n")
        self.assertIn("copied  from sample-test-01", self.check().stdout)

    def test_repeats_an_earlier_chapter_not_a_later_one(self):
        later = self.draft.with_name("ch02-next.md")
        later.write_text("# Two\n\nAnna tied the boat. Mark stayed on the pier.\n")
        self.assertIn("repeated  from 01/ch01", self.check("2").stdout)
        self.assertEqual(self.check("1").returncode, 0)

    def test_missing_draft(self):
        self.assertEqual(self.check("3").returncode, 2)

    def test_freeze_once(self):
        self.assertEqual(self.tool("draft", "freeze", "--chapter", "1").returncode, 0)
        self.draft.write_text("changed")
        self.assertEqual(self.tool("draft", "freeze", "--chapter", "1").returncode, 2)
        self.assertIn("Anna tied", (self.draft.parent / "snapshots/ch01-v0.md").read_text())


class ReadersTest(ChapterTest):
    def reader(self, cmd, check="prose", *args):
        return self.tool("readers", cmd, str(self.draft), "--check", check, "--dir", "r", *args)

    def reply(self, name, *flags):
        path = self.root / name
        path.write_text("```json\n" + json.dumps({"notes": ["n"], "flags": list(flags)}) + "\n```")
        return str(path)

    def flag(self, *flags):
        self.reader("prompt")
        return self.reader("add", "prose", "--reply", self.reply("a.json", *flags))

    def test_cold_reader_learns_nothing_about_the_plan(self):
        self.reader("prompt", "cold")
        text = (self.root / "r/cold.prompt.md").read_text()
        self.assertIn("Anna tied the boat", text)
        self.assertNotIn(str(self.draft), text)

    def test_prose_reader_gets_style_and_verdicts(self):
        self.write("HARNESS.md", "## Naturalness examples\nkeep the pomp\n\n## Other\nsecret\n")
        self.reader("prompt")
        text = (self.root / "r/prose.prompt.md").read_text()
        self.assertIn("First person, past.", text)
        self.assertIn("keep the pomp", text)
        self.assertNotIn("secret", text)

    def test_only_exact_quotes_survive_and_readers_merge(self):
        self.reader("prompt")
        a = self.reply("a.json", {"quote": "tied the boat", "problem": "p1", "fix": "moored the boat"},
                       {"quote": "never written", "problem": "p"})
        b = self.reply("b.json", {"quote": "Anna tied", "problem": "p2"}, {"quote": "on the pier", "problem": "p3"})
        r = self.reader("add", "prose", "--reply", a, "--reply", b)
        self.assertIn("flags=2 dropped=1", r.stdout)
        report = (self.root / "r/prose.report.md").read_text()
        self.assertLess(report.index("p1"), report.index("p3"))

    def test_apply_takes_only_what_was_accepted(self):
        self.flag({"quote": "tied the boat", "problem": "p", "fix": "moored the boat"},
                 {"quote": "on the pier", "problem": "p", "fix": "on the quay"})
        self.assertEqual(self.reader("apply").returncode, 2)
        self.assertEqual(self.reader("apply", "prose", "--take", "1").returncode, 0)
        text = self.draft.read_text()
        self.assertIn("moored the boat. Mark stayed on the pier", text)
        self.assertTrue(text.startswith("---\nstatus: draft"))
        self.assertIn("text changed", self.reader("apply", "prose", "--take", "1").stdout)

    def test_unreadable_reply(self):
        self.reader("prompt")
        (self.root / "bad.json").write_text("sorry, no")
        self.assertEqual(self.reader("add", "prose", "--reply", "bad.json").returncode, 2)

    def test_run_without_outside_readers_or_key(self):
        self.assertIn("no outside readers", self.reader("run").stdout)
        self.assertIn("OPENROUTER_API_KEY is not set", self.reader("run", "prose", "--model", "x/y").stdout)


if __name__ == "__main__":
    unittest.main()
