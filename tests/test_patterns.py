import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from patterns import hard_rules, parse_card, validate_card  # noqa: E402

LIB = ROOT / "tests/fixtures/library"
VALID = LIB / "cards/romance/touch-not-taken-back.md"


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

    def test_move_without_quote(self):
        p = self.edit("- у неё свой ход: «и не встала»", "- у неё свой ход, без цитаты")
        self.assertIn("move 2 has no quoted evidence", validate_card(p))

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


if __name__ == "__main__":
    unittest.main()
