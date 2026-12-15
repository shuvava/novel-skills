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


if __name__ == "__main__":
    unittest.main()
