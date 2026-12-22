import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from envfile import load_env, parse  # noqa: E402


class EnvfileTest(unittest.TestCase):
    def test_parse_export_and_quotes(self):
        text = "# comment\nexport A=\"value with spaces\"\nB='literal $value'\nC=plain # note\n"
        self.assertEqual(parse(text), {"A": "value with spaces", "B": "literal $value", "C": "plain"})

    def test_shell_wins(self):
        with tempfile.TemporaryDirectory() as d:
            env = Path(d) / ".env"
            env.write_text("NOVEL_TEST_KEY=from-file\n")
            with mock.patch.dict(os.environ, {"NOVEL_TEST_KEY": "from-shell"}):
                load_env(env)
                self.assertEqual(os.environ["NOVEL_TEST_KEY"], "from-shell")


if __name__ == "__main__":
    unittest.main()
