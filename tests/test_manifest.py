import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ManifestTest(unittest.TestCase):
    def test_plugin_manifest(self):
        m = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(m["name"], "novel")
        self.assertEqual(m["version"], "0.1.0")

    def test_marketplace_points_at_repo_root(self):
        m = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(m["name"], "novel-skills")
        self.assertEqual(m["plugins"][0]["name"], "novel")
        self.assertEqual(m["plugins"][0]["source"], "./")

    def test_skill_names_the_scripts_folder(self):
        # Claude Code fills this in only inside a SKILL.md; the Bash tool has no such variable.
        text = (ROOT / "skills/train-pattern/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/scripts", text)


if __name__ == "__main__":
    unittest.main()
