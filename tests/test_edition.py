from tests.test_draft import ChapterTest

SOURCE = """---
status: final
---
# Паром

Анна привязала лодку и посмотрела на Марка, который остался на пирсе и молчал уже десять минут.

— Три монеты, — сказал он. — Или 12, если ночью.

* * *

Домовой Верного щита вздохнул в темноте так громко, что вода пошла кругами от самого берега до паромных цепей.

Утром Анна ушла по мокрым доскам, а паром ещё долго качался, будто не верил, что она его отпустила.
"""
EDITION = """---
title: The Ferry
---
# The Ferry

Anna tied up the boat and looked at Mark, who had stayed on the pier and said nothing for ten minutes now.

"Three coins," he said. "Or 12, at night."

* * *

The brownie of the True Shield sighed in the dark so loudly that rings ran from the bank to the ferry chains.

In the morning Anna left over the wet boards, and the ferry rocked on as if it did not believe she had let it go.
"""
GLOSSARY = """# Glossary

| source | match | target | avoid | kind | page | note |
|---|---|---|---|---|---|---|
| Анна | Анн* | Anna | Anne | name | characters/anna.md | — |
| Марк | Марк* | Mark | — | name | characters/mark.md | — |
| Верный щит | Верн* щит* | True Shield | Faithful Shield | term | — | — |
| домовой | домов* | brownie | domovoi | skin | creatures/domovoi.md | same rules, other looks |
"""


class EditionCase(ChapterTest):
    def setUp(self):
        super().setUp()
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace("title:", "editions: [en, fr]\ntitle:"))
        self.draft.write_text(SOURCE)
        (self.root / "bible/creatures").mkdir()
        (self.root / "bible/creatures/domovoi.md").write_text("---\nlocalization: variable\n---\n")
        self.home = self.root / "editions/en"
        self.home.mkdir(parents=True)
        (self.home / "SHEET.md").write_text("US spelling.\n")
        (self.home / "GLOSSARY.md").write_text(GLOSSARY)
        self.assertEqual(self.ed("prepare").returncode, 0)
        self.out = self.home / "01/ch01-start.md"
        self.out.write_text(EDITION)

    def ed(self, cmd, *args, lang="en"):
        return self.tool("edition", cmd, "--lang", lang, "--chapter", "1", *args)

    def edit(self, a, b, path=None):
        path = path or self.out
        self.assertIn(a, path.read_text())
        path.write_text(path.read_text().replace(a, b))


class EditionTest(EditionCase):
    def test_clean(self):
        r = self.ed("check")
        self.assertEqual((r.returncode, r.stdout), (0, "errors=0 look=0\n"))

    def test_empty_frontmatter(self):
        self.edit("---\ntitle: The Ferry\n---\n", "---\n---\n")
        self.assertEqual(self.ed("check").returncode, 0, self.ed("check").stdout)

    def test_dropped_paragraph(self):
        self.edit('"Three coins," he said. "Or 12, at night."\n\n', "")
        r = self.ed("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Три монеты", r.stdout)

    def test_findings(self):
        self.edit("Anna tied", "Anne tied")
        self.edit("the ferry chains", "the паром chains")
        self.edit('"Three coins," he said. "Or 12, at night."', "— Three coins, he said. Or a dozen.")
        self.edit(" and the ferry rocked on as if it did not believe she had let it go", "")
        out = self.ed("check").stdout
        for part in ("glossary  1: «Anne»", "untranslated  4: паром", "number  2: 12", "dash  2", "length  5: 0."):
            self.assertIn(part, out)

    def test_untranslated_heading(self):
        self.edit("# The Ferry", "# Паром")
        self.assertIn("untranslated  heading: Паром", self.ed("check").stdout)

    def test_terms(self):
        self.assertEqual(self.ed("terms").returncode, 0, self.ed("terms").stdout)
        self.edit("| домовой |", "| x |", self.home / "GLOSSARY.md")
        self.edit("creatures/domovoi.md", "—", self.home / "GLOSSARY.md")
        self.edit("| Марк | Марк*", "| Марк | Мрк*", self.home / "GLOSSARY.md")
        out = self.ed("terms").stdout
        self.assertIn("page  bible/creatures/domovoi.md", out)
        self.assertIn("word  Марка", out)

    def test_source_changed(self):
        self.assertIn("| ch01-start | ok | missing |", self.tool("edition", "status").stdout)
        self.edit("Три монеты", "Две монеты", self.draft)
        self.assertIn("| stale |", self.tool("edition", "status").stdout)
        out = self.ed("stale").stdout
        self.assertIn("replace edition blocks 2-2", out)
        self.assertIn("+ — Две монеты", out)
        self.assertEqual(self.ed("prepare").returncode, 2)  # would lose what changed
        self.assertEqual(self.ed("prepare", "--refreeze").returncode, 0)
        self.assertEqual(self.ed("stale").returncode, 0)

    def test_only_a_final_chapter(self):
        self.edit("status: final", "status: draft", self.draft)
        self.assertIn("not final", self.ed("prepare").stderr)
        self.assertIn("not in `editions:`", self.ed("prepare", lang="de").stderr)

    def test_images(self):
        self.edit("* * *", "![пирс](../art/pier.png)\n\n* * *", self.draft)
        r = self.ed("prepare", "--refreeze")
        self.assertIn("(../../../books/01/art/pier.png)", r.stdout)
        self.edit("* * *", "![the pier](../../../books/01/art/pier.png)\n\n* * *")
        self.assertEqual(self.ed("check").returncode, 0, self.ed("check").stdout)

    def test_say_it_back(self):
        d = self.root / "d"
        self.assertEqual(self.ed("back", "--dir", str(d), "--blocks", "1-2").returncode, 0)
        prompt = (d / "back.prompt.md").read_text()
        self.assertIn("[[2]] \"Three coins", prompt)
        self.assertNotIn("[[4]]", prompt)
        self.assertNotIn("Паром", prompt)
        (d / "back.md").write_text("[[1]] Анна привязала лодку.\n")
        self.assertEqual(self.ed("same", "--dir", str(d)).returncode, 2)
        (d / "back.md").write_text("[[1]] Анна привязала лодку.\n\n[[2]] Три монеты.\n")
        self.assertEqual(self.ed("same", "--dir", str(d)).returncode, 0)
        self.assertIn("same rules, other looks", (d / "same.prompt.md").read_text())

    def test_native_reader_is_not_told_the_source(self):
        d = self.root / "d"
        r = self.tool("readers", "prompt", str(self.out), "--check", "native", "--dir", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (d / "native.prompt.md").read_text()
        self.assertIn("US spelling.", text)
        self.assertNotIn("editions/en", text)
