import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from patterns import (  # noqa: E402
    LibraryNotFound,
    build_index,
    hard_rules,
    normalise_words,
    parse_card,
    resolve_library,
    shared_runs,
    validate_card,
)

LIB = ROOT / "tests/fixtures/library"
VALID = LIB / "cards/romance/touch-not-taken-back.md"
SERIES_DIR = ROOT / "tests/fixtures/series"


class TempLibrary(unittest.TestCase):
    """Each test gets a copy of the fixture library it may change."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.lib = self.tmp / "library"
        shutil.copytree(LIB, self.lib)
        self.card = self.lib / "cards/romance/touch-not-taken-back.md"

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, old, new):
        text = self.card.read_text()
        self.assertIn(old, text)
        self.card.write_text(text.replace(old, new, 1))
        return self.card


class ValidateCardTest(TempLibrary):
    def test_valid_fixture(self):
        self.assertEqual(validate_card(VALID, LIB), [])

    def test_missing_layer(self):
        p = self.edit("## 5. Never\n- не называть влюблённость словами\n- не закрывать момент шуткой рассказчика\n", "")
        self.assertIn("missing layer: 5. Never", validate_card(p))

    def test_layers_out_of_order(self):
        text = self.card.read_text()
        cover = "## 2. Cover\n- бытовая поломка: дело настоящее и доходит до конца\n\n"
        text = text.replace(cover, "")
        text = text.replace("## 6. Sound", cover + "## 6. Sound")
        self.card.write_text(text)
        self.assertIn("layers out of order", " ".join(validate_card(self.card)))

    def test_bad_status(self):
        p = self.edit("status: approved", "status: final")
        self.assertIn("status must be draft or approved", validate_card(p))

    def test_id_path_mismatch(self):
        p = self.edit("id: romance/touch-not-taken-back", "id: romance/other")
        self.assertIn("id romance/other does not match path romance/touch-not-taken-back", validate_card(p))

    def test_anchor_count(self):
        p = self.edit("- Мы сидели на бордюре, и ни один из нас не торопился его переворачивать.\n", "")
        self.assertIn("anchors: need 2-4, found 1", validate_card(p))
        extra = "".join(f"- строка номер {i}\n" for i in range(4))
        self.card.write_text(self.card.read_text() + extra)
        self.assertIn("anchors: need 2-4, found 5", validate_card(self.card))

    def test_anchor_too_long(self):
        long_anchor = " ".join(["слово"] * 26)
        p = self.edit("- Покраснела почему-то она.", "- " + long_anchor)
        self.assertIn("anchor 1 has 26 words (max 25)", validate_card(p))

    def test_wrapped_anchor_counts_as_one(self):
        half = " ".join(["слово"] * 20)
        p = self.edit("- Покраснела почему-то она.", f"- {half}\n  {half}")
        self.assertIn("anchor 1 has 40 words (max 25)", validate_card(p))

    def test_wrapped_never_is_one_hard_rule(self):
        p = self.edit("- не называть влюблённость словами", "- не называть\n  влюблённость словами")
        self.assertEqual(hard_rules(parse_card(p)), hard_rules(parse_card(VALID)))

    def test_move_without_quote(self):
        p = self.edit("- у неё свой ход: «и не встала»", "- у неё свой ход, без цитаты")
        self.assertIn("move 2 has no quoted evidence", validate_card(p))

    def test_move_quote_too_long(self):
        long_quote = " ".join(["слово"] * 26)
        p = self.edit("- у неё свой ход: «и не встала»", "- у неё свой ход: «" + long_quote + "»")
        self.assertIn("move 2 quote has 26 words (max 25)", validate_card(p))

    def test_empty_never(self):
        p = self.edit("- не называть влюблённость словами\n- не закрывать момент шуткой рассказчика\n", "")
        self.assertIn("layer 5. Never is empty", validate_card(p))

    def test_missing_sample(self):
        p = self.edit("source: sample-test-01", "source: sample-absent")
        self.assertIn("source sample-absent: samples/sample-absent.md not found", validate_card(p, self.lib))

    def test_hard_rules(self):
        self.assertEqual(
            hard_rules(parse_card(VALID)),
            ["не называть влюблённость словами", "не закрывать момент шуткой рассказчика", "без мата"],
        )


class ResolveLibraryTest(TempLibrary):
    def test_resolve_arg_wins(self):
        self.assertEqual(resolve_library(str(LIB), SERIES_DIR, {"NOVEL_PATTERNS": "/x"}), LIB)

    def test_resolve_env(self):
        self.assertEqual(resolve_library(None, self.tmp, {"NOVEL_PATTERNS": str(LIB)}), LIB)

    def test_resolve_series_md(self):
        self.assertEqual(resolve_library(None, SERIES_DIR, {}), LIB.resolve())

    def test_resolve_cwd_is_library(self):
        self.assertEqual(resolve_library(None, LIB, {}), LIB)

    def test_resolve_expands_tilde(self):
        target = self.tmp / "lib with space"
        target.mkdir()
        self.assertEqual(resolve_library("~/lib with space", self.tmp, {"HOME": str(self.tmp)}), target)

    def test_resolve_bad_arg_fails_even_with_env(self):
        with self.assertRaises(LibraryNotFound) as e:
            resolve_library(str(self.tmp / "typo"), SERIES_DIR, {"NOVEL_PATTERNS": str(LIB)})
        self.assertIn("--library", str(e.exception))

    def test_resolve_missing_env_fails(self):
        with self.assertRaises(LibraryNotFound):
            resolve_library(None, SERIES_DIR, {"NOVEL_PATTERNS": str(self.tmp / "typo")})

    def test_resolve_error_lists_sources(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        with self.assertRaises(LibraryNotFound) as e:
            resolve_library(None, empty, {})
        for s in ("--library", "NOVEL_PATTERNS", "SERIES.md", "cwd"):
            self.assertIn(s, str(e.exception))


class BuildIndexTest(TempLibrary):
    def test_index_lists_cards(self):
        self.assertIn(
            "- [romance/touch-not-taken-back](cards/romance/touch-not-taken-back.md) — approved — ",
            build_index(LIB),
        )

    def test_duplicate_id(self):
        shutil.copy(self.card, self.lib / "cards/romance/copy.md")
        with self.assertRaises(ValueError) as e:
            build_index(self.lib)
        self.assertIn("duplicate id romance/touch-not-taken-back", str(e.exception))


NINE = "она смотрела на него так долго что забыла про чай"
NINE_NORMALISED = "она смотрела на него так долго что забыла про чай"
SEVEN = "ветер гнал по улице сухие листья мимо"
TWELVE = "раз два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать"


class SharedRunsTest(unittest.TestCase):
    def test_no_overlap(self):
        self.assertEqual(shared_runs("один два три", "четыре пять шесть"), [])

    def test_long_run_flagged(self):
        self.assertEqual(shared_runs("А " + NINE + " конец.", "Начало " + NINE + "."), [NINE_NORMALISED])

    def test_seven_words_ok(self):
        self.assertEqual(shared_runs("x " + SEVEN + " y", "z " + SEVEN + " w"), [])

    def test_normalises_yo_quotes_dashes(self):
        a = "«Ещё немного», — сказала она и посмотрела на него долго-долго."
        b = '"Еще немного" - сказала она и посмотрела на него долго-долго'
        self.assertEqual(len(shared_runs(a, b)), 1)

    def test_soft_hyphen_does_not_hide_copy(self):
        src = "она смотрела на него так долго что совершенно забыла про остывший чай"
        self.assertEqual(len(shared_runs(src.replace("совершенно", "совер\u00adшенно"), src)), 1)

    def test_dash_variants_inside_word(self):
        a = "и кто-то снова постучал в дверь его маленькой комнаты под самой крышей"
        b = a.replace("кто-то", "кто\u2013то")
        self.assertEqual(shared_runs(a, b), [shared_runs(a, a)[0]])

    def test_decomposed_yo_and_stress_marks(self):
        a = "она сидела у окна и ждала ещё немного пока на улице не стемнело"
        b = a.replace("ещё", "е\u0308ще\u0301")
        self.assertEqual(len(shared_runs(a, b)), 1)

    def test_short_i_kept(self):
        self.assertEqual(normalise_words("чай"), ["чай"])

    def test_maximal_runs_only(self):
        self.assertEqual(len(shared_runs(TWELVE, TWELVE)), 1)


SCRIPT = ROOT / "scripts/patterns.py"


def run(*args, cwd=None):
    env = {k: v for k, v in os.environ.items() if k != "NOVEL_PATTERNS"}
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        cwd=cwd or ROOT, capture_output=True, text=True, env=env,
    )


class CliTest(TempLibrary):
    def test_cli_validate_ok(self):
        r = run("validate", VALID, "--library", LIB)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "OK romance/touch-not-taken-back"))

    def test_cli_validate_reports_existing_approved(self):
        draft = self.tmp / "draft.md"
        draft.write_text(VALID.read_text().replace("status: approved", "status: draft"))
        r = run("validate", draft, "--library", LIB)
        self.assertEqual(r.returncode, 1)
        self.assertIn("EXISTS approved romance/touch-not-taken-back", r.stdout)

    def test_cli_validate_reports_existing_draft(self):
        self.edit("status: approved", "status: draft")
        new = self.tmp / "new.md"
        new.write_text(self.card.read_text())
        r = run("validate", new, "--library", self.lib)
        self.assertEqual(r.returncode, 1)
        self.assertIn("EXISTS draft romance/touch-not-taken-back", r.stdout)

    def test_cli_index_check_stale(self):
        (self.lib / "INDEX.md").write_text("# hand-edited\n")
        self.assertEqual(run("index", "--check", "--library", self.lib).returncode, 1)

    def test_cli_index_writes(self):
        run("index", "--library", self.lib)
        self.assertEqual((self.lib / "INDEX.md").read_text(), build_index(self.lib))

    def test_cli_overlap(self):
        copied = self.tmp / "scene.md"
        copied.write_text("Утром. Мы сидели на бордюре, велосипед лежал кверху колёсами, и ни один из нас.\n")
        r = run("overlap", copied, "--sample", "sample-test-01", "--library", LIB)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stdout.strip())

    def test_cli_no_library(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        r = run("index", cwd=empty)
        self.assertEqual(r.returncode, 2)
        self.assertIn("NOVEL_PATTERNS", r.stderr)


if __name__ == "__main__":
    unittest.main()
