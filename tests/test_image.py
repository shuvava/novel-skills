import base64
import contextlib
import io
import json
import os
import shutil
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from tests.test_plan import ROOT
from tests.test_release import AHEAD, ReleaseCase

sys.path.insert(0, str(ROOT / "scripts"))
import image  # noqa: E402

SHEET = "```locked-full\nAnna: grey eyes,\nred coat.\n```\n\n```locked-short\nAnna: red coat.\n```\n"
PROMPT = "# x\n\n```prompt\nSHOT: Image 1 is Anna. Anna: grey eyes, red coat.\n```\n\n```prompt 2\nEdit Image 1. A blue door.\n```\n"
MODEL = "google/gemini-3.1-flash-image"


class ImageCase(ReleaseCase):
    def setUp(self):
        super().setUp()
        self.art = self.root / "illustration"
        (self.art / "images/01").mkdir(parents=True)
        self.png = self.art / "images/01/ch01.png"
        self.png.write_bytes(b"png")
        self.prompt, self.sheet = self.art / "ch01.md", self.art / "anna.md"
        self.prompt.write_text(PROMPT)
        self.sheet.write_text(SHEET)

    def img(self, *args):
        return self.tool("image", *args)

    def place(self, anchor="Марка, который остался", path=None):
        return self.img("place", "--chapter", "1", "--image", str(path or self.png), "--anchor", anchor, "--caption", "Пирс")


class CheckTest(ImageCase):
    def check(self, *args, model=MODEL):
        return self.img("check", str(self.prompt), "--model", model, *args)

    def test_locked_block_word_for_word(self):
        r = self.check("--sheet", str(self.sheet))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("anna.md: locked-full, word for word", r.stdout)
        self.prompt.write_text(PROMPT.replace("grey eyes", "gray eyes"))
        r = self.check("--sheet", str(self.sheet))
        self.assertEqual(r.returncode, 1)
        self.assertIn("changed", r.stdout)

    def test_sizes_and_labels(self):
        self.prompt.write_text("```prompt\nImage 1 Image 3 " + "word " * 200 + "\n```\n")
        out = self.check(model="qwen/qwen-image-3").stdout
        self.assertIn("over the limit", out)
        self.assertIn("do not run from 1", out)
        self.assertEqual(self.check(model="nobody/none").returncode, 2)

    def test_film_series_refuses_drawing_words(self):
        film = "SHOT: a wide shot.\nStyle: a photorealistic still from a live-action film.\nAVOID: anime, illustration.\n"
        cases = ((film, 0), (film.replace("a wide shot", "a wide shot, concept art"), 1), ("SHOT: a wide shot.\n", 1),
                 ("Edit Image 1. A blue door.\n", 0))
        for look, codes in (("film", [c for _, c in cases]), ("drawn", [0] * len(cases))):
            s = self.root / "SERIES.md"
            text = s.read_text()
            s.write_text(text.replace("title:", f"picture_look: {look}\ntitle:", 1))
            for (body, _), code in zip(cases, codes):
                self.prompt.write_text(f"```prompt\n{body}```\n")
                r = self.check()
                self.assertEqual(r.returncode, code, (look, body, r.stdout))
            s.write_text(text)

    def test_block_by_label_and_by_position(self):
        self.prompt.write_text("```prompt 2\nfirst\n```\n```prompt\nsecond\n```\n")
        self.assertEqual(image.prompt_of(self.prompt, "2"), "first")
        self.prompt.write_text("```prompt a\nfirst\n```\n```prompt\nsecond\n```\n")
        self.assertEqual(image.prompt_of(self.prompt, "2"), "second")
        self.assertEqual(self.check("--block", "9").returncode, 2)


class PlaceTest(ImageCase):
    def test_place_is_one_line_and_repeats_safely(self):
        before = self.draft.read_text()
        r = self.place()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("editions are behind now: en", r.stdout)
        line = "\n\n![Пирс](../../../illustration/images/01/ch01.png)"
        self.assertEqual(self.draft.read_text().replace(line, "", 1), before)
        self.assertIn("десять минут." + line + "\n\n— Три", self.draft.read_text())
        self.assertIn("unchanged", self.place().stdout)
        jpg = self.png.with_suffix(".jpg")  # approved again, from another model, at another place
        shutil.copy(self.png, jpg)
        self.assertEqual(self.place("Три монеты", jpg).returncode, 0)
        self.assertEqual(self.draft.read_text().count("!["), 1)
        self.assertEqual(self.draft.read_text().replace("\n\n![Пирс](../../../illustration/images/01/ch01.jpg)", ""), before)

    def test_unclear_anchor_writes_nothing(self):
        before = self.draft.read_text()
        for anchor in ("нет такого", "Анна", " "):
            self.assertEqual(self.place(anchor).returncode, 2, anchor)
        self.assertEqual(self.draft.read_text(), before)

    def test_live_refused_queued_noted(self):
        self.assertEqual(self.record("ru", "--late").returncode, 0)
        r = self.place()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("uploaded again", r.stdout)
        ledger = self.root / "books/01/publish/LEDGER.md"
        ledger.write_text(ledger.read_text().replace(AHEAD, "2020-01-01T16:00Z"))
        r = self.place("Три монеты")
        self.assertEqual(r.returncode, 2)
        self.assertIn("live (ru)", r.stderr)

    def test_clean_keeps_what_is_not_a_round(self):
        folder = self.png.parent
        for name in ("ch01-r1.png", "ch01-r2.jpg", "ch01-notes.png", "ch02-r1.png"):
            (folder / name).write_bytes(b"x")
        self.assertEqual(self.img("clean", "--chapter", "1").returncode, 2)
        self.place()
        self.assertIn("deleted=2", self.img("clean", "--chapter", "1").stdout)
        self.assertEqual({p.name for p in folder.iterdir()}, {"ch01.png", "ch01-notes.png", "ch02-r1.png"})

    def test_gate_waits_for_an_owed_picture(self):
        s = self.root / "SERIES.md"
        s.write_text(s.read_text().replace("title:", "pictures: every\ntitle:", 1))
        self.assertIn("has none: illustrate", self.rel("gate", "--chapter", "1").stdout)
        self.place()
        self.assertNotIn("has none: illustrate", self.rel("gate", "--chapter", "1").stdout)


class GenerateTest(ImageCase):
    def run_it(self, *args, answer=None, error=None):
        out = io.StringIO()
        reply = mock.MagicMock()
        reply.__enter__.return_value = io.BytesIO(json.dumps(answer or {}).encode())
        with mock.patch.object(image.urllib.request, "urlopen", side_effect=error, return_value=reply) as sent, \
                mock.patch.object(image.time, "sleep"), mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "k"}), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = image.main(["generate", str(self.prompt), "--model", MODEL, "--out", str(self.art / "new"), *args])
        return code, out.getvalue(), sent

    def test_saves_and_never_overwrites(self):
        good = {"data": [{"b64_json": base64.b64encode(b"img").decode(), "media_type": "image/jpeg"}], "usage": {"cost": 0.07}}
        args = ("--ref", str(self.png), "--name", "ch01-r1", "--quality", "medium")
        code, out, sent = self.run_it(*args, answer=good)
        self.assertEqual((code, (self.art / "new/ch01-r1.jpg").read_bytes()), (0, b"img"))
        self.assertIn("$0.07", out)
        self.assertEqual(len(json.loads(sent.call_args[0][0].data)["input_references"]), 1)
        self.assertEqual(json.loads(sent.call_args[0][0].data)["quality"], "medium")
        code, _, sent = self.run_it(*args, answer=good)
        self.assertEqual((code, sent.called), (2, False))

    def test_references_must_match_the_labels(self):
        code, out, sent = self.run_it()
        self.assertEqual((code, sent.called), (2, False))
        self.assertIn("names 1 images, --ref gives 0", out)

    def test_errors(self):
        ref = ("--ref", str(self.png))
        busy = urllib.error.HTTPError("u", 502, "x", None, io.BytesIO(b"busy"))
        code, out, sent = self.run_it(*ref, error=busy)
        self.assertEqual((code, sent.call_count), (1, 3))
        code, out, sent = self.run_it(*ref, error=urllib.error.URLError("reset"))
        self.assertEqual((code, sent.call_count), (1, 1))  # it may have been billed
        code, out, _ = self.run_it(*ref, answer={"data": []})
        self.assertEqual(code, 1)
        self.assertFalse(list(self.art.glob("new/*")))


if __name__ == "__main__":
    unittest.main()
