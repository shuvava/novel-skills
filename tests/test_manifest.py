import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ManifestTest(unittest.TestCase):
    def test_plugin_manifest(self):
        m = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(m["name"], "novel")
        self.assertEqual(m["version"], "0.6.0")

    def test_marketplace_points_at_repo_root(self):
        m = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(m["name"], "novel-skills")
        self.assertEqual(m["plugins"][0]["name"], "novel")
        self.assertEqual(m["plugins"][0]["source"], "./")

    def test_skill_names_the_scripts_folder(self):
        # Claude Code fills this in only inside a SKILL.md; the Bash tool has no such variable.
        for name in ("train-pattern", "plan-book", "write-chapter", "reconcile", "naturalize", "localize", "publish",
                     "refine-harness", "bible-lint", "cover", "illustrate"):
            text = (ROOT / f"skills/{name}/SKILL.md").read_text(encoding="utf-8")
            self.assertIn("${CLAUDE_PLUGIN_ROOT}/scripts", text)

    def test_skills_follow_the_shared_shape(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path.parent.name):
                self.assertIn(f"\nname: {path.parent.name}\n", text)
                for part in ("Use when ONLY when", "Do NOT use", "## Mode", "## Inputs required", "## Persistent state"):
                    self.assertIn(part, text)
                for link in re.findall(r"\]\(([^)#:]+)\)", text):
                    self.assertTrue((path.parent / link).is_file(), link)

    def test_no_fanfic_leftovers(self):
        for path in (ROOT / "skills").rglob("*.md"):
            with self.subTest(path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8").lower(), r"canon|fanon|\bfic\b|fanfic|\[src:")


if __name__ == "__main__":
    unittest.main()
