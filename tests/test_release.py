import json

from tests.test_edition import EditionCase

AHEAD, LATER = "2100-01-01T16:00Z", "2100-01-04T16:00Z"  # a Friday and the next Monday


class ReleaseCase(EditionCase):
    def setUp(self):
        super().setUp()
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace("editions: [en, fr]", "editions: [en]"))
        self.assertEqual(self.rel("init").returncode, 0)
        self.sites = self.root / "books/01/publish/SITES.md"
        lines = self.sites.read_text().splitlines()
        lines = [x for x in lines if not x.startswith(("| ru |", "| en |"))]
        self.sites.write_text("\n".join(lines) + "\n"
                              "| ru | author-today | https://a.example/1 | Глава {n}. {title} | галочка ИИ |\n"
                              "| en | royal-road | https://r.example/1 | Chapter {n}: {title} | AI-Generated |\n")

    def rel(self, cmd, *args):
        return self.tool("release", cmd, *args)

    def verify(self, lang, text=None, *args):
        path = self.root / f"back-{lang}.txt"
        body = (self.draft if lang == "ru" else self.out).read_text().split("\n# ")[1].split("\n", 1)[1]
        path.write_text(text or body)
        return self.rel("verify", "--chapter", "1", "--lang", lang, "--against", str(path), *args)

    def record(self, lang, *args, ch="1", at=AHEAD, verify=True):
        if verify:
            self.assertEqual(self.verify(lang).returncode, 0)
        return self.rel("record", "--chapter", ch, "--lang", lang, "--url", f"https://x.example/{lang}{ch}", "--at", at, *args)


class ReleaseTest(ReleaseCase):
    def test_gate(self):
        r = self.rel("gate", "--chapter", "1")
        self.assertEqual((r.returncode, r.stdout), (0, "editions=2 blocked=0\n"))
        self.edit("Три монеты", "Две монеты", self.draft)
        self.edit("AI-Generated", "—", self.sites)
        self.edit("status: final", "status: final\nchapter: 4", self.draft)
        out = self.rel("gate", "--chapter", "1").stdout
        self.assertIn("its frontmatter says chapter 4", out)
        self.assertIn("nothing was exported", self.rel("export", "--chapter", "1").stderr)
        self.assertIn("BLOCKED: en: `ai label` is empty", out)
        self.assertIn("BLOCKED: en: the edition is behind", out)

    def test_gate_reads_the_edition_check(self):
        self.edit("Anna tied", "Anne tied")
        self.assertIn("en: edition.py check has errors (errors=1", self.rel("gate", "--chapter", "1").stdout)

    def test_export_and_read_back(self):
        self.edit("Three coins", "*Three* coins & \\*one\\*")
        r = self.rel("export", "--chapter", "1")
        self.assertEqual(r.returncode, 0, r.stdout)
        page = self.root / "books/01/publish/out/en/ch01.html"
        self.assertIn("<em>Three</em> coins &amp; *one*", page.read_text())
        self.assertEqual(json.loads(page.with_suffix(".json").read_text())["title"], "Chapter 1: The Ferry")
        args = ("verify", "--chapter", "1", "--lang", "en", "--against")
        self.assertEqual(self.rel(*args, str(page)).returncode, 0)
        self.assertEqual(self.rel(*args, str(page.with_suffix(".txt"))).returncode, 0)
        page.write_text(page.read_text().replace("Or 12", "Or 13"))
        self.assertIn("DIFFERS", self.rel(*args, str(page)).stdout)

    def test_one_moment_for_all(self):
        self.assertIn("still to send: en", self.record("ru").stdout)
        self.assertIn("ch01: release incomplete, not sent: en", self.rel("status").stdout)
        self.assertIn("the other editions go out at", self.record("en", at=LATER).stderr)
        self.assertIn("next=ch01 queued=1", self.rel("status").stdout)
        self.assertIn("book's address", self.rel("record", "--chapter", "1", "--lang", "en", "--at", AHEAD,
                                                  "--url", "https://r.example/1").stderr)
        self.assertIn("release complete", self.record("en").stdout)
        r = self.rel("status")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("queued=1", r.stdout)

    def test_late_edition(self):
        self.record("ru")
        self.assertEqual(self.record("en", "--late", at=LATER).returncode, 0)
        self.assertIn(LATER, self.rel("slot").stdout)  # the rhythm still counts from the first edition

    def test_site_typography(self):
        text = self.out.read_text().split("\n# ")[1].split("\n", 1)[1].replace('"', "”")
        self.assertIn("only dashes, quotes", self.verify("en", text).stdout)
        self.assertEqual(self.verify("en", text, "--allow-typography").returncode, 0)

    def test_order(self):
        (self.root / "books/01/drafts/ch02-next.md").write_text(self.draft.read_text())
        self.assertIn("ru: ch01 has not gone out", self.rel("gate", "--chapter", "2").stdout)
        self.verify("ru")
        self.rel("verify", "--chapter", "2", "--lang", "ru", "--against", str(self.root / "back-ru.txt"))
        self.assertIn("chapters go in order", self.record("ru", ch="2", verify=False).stderr)

    def test_slots(self):
        self.record("ru")
        out = self.rel("slot", "--count", "2").stdout.splitlines()
        self.assertEqual([x[:17] for x in out], ["2100-01-04T16:00Z", "2100-01-05T16:00Z"])
        self.edit("days: mon-fri", "every_days: 2", self.sites)
        self.assertIn("2100-01-03T16:00Z", self.rel("slot").stdout)

    def test_queued_text_may_change(self):
        self.record("ru")
        self.edit("Три монеты", "Пять золотых монет", self.draft)
        self.assertIn("queued CHANGED", self.rel("status").stdout)
        self.assertEqual(self.rel("errata", "--chapter", "1", "--lang", "ru").returncode, 0)
        again = ("record", "--chapter", "1", "--lang", "ru", "--url", "https://x.example/ru1")
        self.assertIn("was not verified", self.rel(*again).stderr)
        self.verify("ru")
        r = self.rel(*again)
        self.assertIn(f"v2 {AHEAD}", r.stdout)
        self.assertEqual(self.rel("move", "--chapter", "1", "--lang", "ru", "--at", LATER).returncode, 0)
        self.assertNotIn(AHEAD, (self.root / "books/01/publish/LEDGER.md").read_text())

    def test_live_text_takes_typos_only(self):
        self.record("ru", at="2020-01-01T16:00Z")
        errata = ("errata", "--chapter", "1", "--lang", "ru")
        self.edit("привязала", "превязала", self.draft)
        r = self.rel(*errata)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("typo  1", r.stdout)
        self.edit("12", "13", self.draft)
        self.assertEqual(self.rel(*errata).returncode, 1)
        self.assertIn("only a chapter still waiting", self.rel("move", "--chapter", "1", "--lang", "ru", "--at", LATER).stderr)

