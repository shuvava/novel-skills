import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import evals  # noqa: E402
from evals import checklist, main, prepare, resolve_pair  # noqa: E402
from patterns import parse_card, shared_runs  # noqa: E402

LIB = ROOT / "tests/fixtures/library"
CARD_ID = "romance/touch-not-taken-back"


class EvalTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.lib = self.tmp / "library"
        shutil.copytree(LIB, self.lib)
        self.card = parse_card(self.lib / f"cards/{CARD_ID}.md")
        self.sample = (self.lib / "samples/sample-test-01.md").read_text()

    def tearDown(self):
        self._tmp.cleanup()

    def run_main(self, *argv, env=None):
        out = io.StringIO()
        with mock.patch.dict(os.environ, env or {}, clear=env is not None), redirect_stdout(out):
            code = main([*argv, "--library", str(self.lib)])
        return code, out.getvalue()

    def make_run(self, scenes=True):
        run = prepare(self.lib, CARD_ID, "romance", "none", run_id="2026-12-13-test-1")
        if scenes:
            for req in ("r1", "r2", "r3"):
                (run / req / "A.md").write_text(f"Сцена с карточкой для {req}.")
                (run / req / "B.md").write_text(f"Сцена без карточки для {req}.")
        return run

    def reply(self, run, judge, req, order, winner):
        (run / req / f"{judge}.{order}.json").write_text(
            json.dumps({"raw": "", "parsed": None if winner is None else {"winner": winner}})
        )


class PrepareTest(EvalTestCase):
    def test_prepare_writes_prompts(self):
        run = self.make_run(scenes=False)
        prompts = sorted(p.relative_to(run).as_posix() for p in run.glob("*/*.prompt.md"))
        self.assertEqual(len(prompts), 6)
        meta = json.loads((run / "run.json").read_text())
        self.assertEqual(meta["requests"], ["r1", "r2", "r3"])
        self.assertEqual((meta["card"], meta["baseline"]), (CARD_ID, "none"))

    def test_prompt_A_contains_card_not_sample(self):
        prompt = (self.make_run(scenes=False) / "r1/A.prompt.md").read_text()
        self.assertIn("касание рук во время дела", prompt)
        anchors = "\n".join(self.card.layers["anchors"])
        allowed = set(shared_runs(anchors, self.sample))
        self.assertTrue(set(shared_runs(prompt, self.sample)) <= allowed)

    def test_both_prompts_name_the_scene_type(self):
        run = self.make_run(scenes=False)
        for side in ("A", "B"):
            self.assertIn("Scene type: romance", (run / f"r1/{side}.prompt.md").read_text())

    def test_prompt_length_is_configurable(self):
        run = prepare(self.lib, CARD_ID, "romance", "none", run_id="2026-12-13-len-1", words="1200-1500")
        for side in ("A", "B"):
            text = (run / f"r1/{side}.prompt.md").read_text()
            self.assertIn("1200-1500 words", text)
            self.assertNotIn("600-800", text)

    def test_prompt_A_marks_move_quotes_as_never_copy(self):
        prompt = (self.make_run(scenes=False) / "r1/A.prompt.md").read_text()
        self.assertIn("## 4. Moves (quotes show the technique — never copy them)", prompt)

    def test_prompt_B_baseline_none_has_no_card(self):
        prompt = (self.make_run(scenes=False) / "r1/B.prompt.md").read_text()
        self.assertNotIn("касание рук во время дела", prompt)
        self.assertIn("Двое незнакомых застряли в лифте", prompt)


class JudgeTest(EvalTestCase):
    def test_checklist_from_card(self):
        self.assertIn("Is this rule kept: не называть влюблённость словами?", checklist(self.card))

    def test_order_swap_consistent(self):
        self.assertEqual(resolve_pair({"winner": "X"}, {"winner": "Y"}), "A")

    def test_order_swap_inconsistent_is_tie(self):
        self.assertEqual(resolve_pair({"winner": "X"}, {"winner": "X"}), "tie")

    def test_bad_reply_is_error(self):
        self.assertEqual(resolve_pair(None, {"winner": "Y"}), "error")

    def test_judge_without_key_skips(self):
        (self.lib / "evals/config.md").write_text("---\njudges: [claude, openai/some-model]\n---\n")
        run = self.make_run()
        cwd = os.getcwd()
        os.chdir(self.tmp)
        try:
            code, out = self.run_main("judge", str(run), env={"HOME": str(self.tmp)})
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        self.assertIn("OPENROUTER_API_KEY", out)

    def test_judge_calls_both_orders(self):
        run = self.make_run()
        main(["judge-prompt", str(run), "--library", str(self.lib)])
        with mock.patch("evals.call", return_value='{"winner": "X"}') as call:
            code, _ = self.run_main("judge", str(run), "--judge", "openai/some-model",
                                    env={"OPENROUTER_API_KEY": "test", "HOME": str(self.tmp)})
        self.assertEqual(code, 0)
        self.assertEqual(call.call_count, 6)
        self.assertTrue((run / "r1/openai-some-model.2.json").is_file())


class TallyVerdictTest(EvalTestCase):
    def test_tally_picks_disagreements_first(self):
        run = self.make_run()
        for judge, picks in (("claude", ("X", "X", "tie")), ("gpt", ("X", "Y", "tie"))):
            for req, w in zip(("r1", "r2", "r3"), picks):
                self.reply(run, judge, req, 1, w)
                self.reply(run, judge, req, 2, {"X": "Y", "Y": "X", "tie": "tie"}[w])
        main(["tally", str(run), "--library", str(self.lib)])
        key = json.loads((run / "key.json").read_text())
        self.assertEqual(list(key), ["r2", "r3", "r1"])

    def test_blind_sheet_hides_labels(self):
        run = self.make_run()
        self.reply(run, "claude", "r1", 1, "X")
        self.reply(run, "claude", "r1", 2, "Y")
        main(["tally", str(run), "--library", str(self.lib)])
        blind = (run / "blind.md").read_text()
        for leak in ("A.md", "B.md", "Scene A", "Scene B", "card", "baseline", "claude", "winner"):
            self.assertNotIn(leak, blind)
        self.assertIn("Сцена с карточкой для r1", blind)

    def test_verdict_maps_through_key(self):
        run = self.make_run()
        (run / "key.json").write_text(json.dumps({"r1": {"1": "B", "2": "A"}}))
        main(["verdict", str(run), "--req", "r1", "--pick", "1", "--library", str(self.lib)])
        line = json.loads((self.lib / "evals/log.jsonl").read_text().splitlines()[-1])
        self.assertEqual((line["req"], line["author"], line["card"]), ("r1", "B", CARD_ID))

    def test_report_agreement(self):
        log = self.lib / "evals/log.jsonl"
        rows = [
            {"card": CARD_ID, "author": "A", "judges": {"claude": "A"}},
            {"card": CARD_ID, "author": "B", "judges": {"claude": "A"}},
        ]
        log.write_text("".join(json.dumps(r) + "\n" for r in rows))
        code, out = self.run_main("report", "--card", CARD_ID)
        self.assertEqual(code, 0)
        self.assertIn("claude: 1/2 (50%)", out)
        self.assertIn("A won 1, lost 1, tied 0", out)


if __name__ == "__main__":
    unittest.main()
