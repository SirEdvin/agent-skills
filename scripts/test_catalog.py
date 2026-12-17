"""Repository release checks, independent of the empty-scaffold validator."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills/openspec-readiness-review/assets"


class CatalogTests(unittest.TestCase):
    def test_readme_matches_published_packages(self):
        names = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(names)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        catalog = readme.split("## Skills\n", 1)[1].split("\n## ", 1)[0]
        entries = re.findall(r"^\| \[([^]]+)\]\(skills/([^/]+)/SKILL\.md\)", catalog, re.M)
        self.assertEqual(sorted(entries), [(name, name) for name in names])

    def test_evaluation_inputs_are_neutral_and_paired(self):
        cases = json.loads((ASSETS / "review-cases.json").read_text(encoding="utf-8"))["cases"]
        expected = json.loads((ASSETS / "review-expectations.json").read_text(encoding="utf-8"))["cases"]
        for records in (cases, expected):
            ids = [row["id"] for row in records]
            self.assertTrue(ids)
            self.assertTrue(all(isinstance(key, str) and key.strip() for key in ids))
            self.assertEqual(len(set(ids)), len(ids))
        self.assertCountEqual([c["id"] for c in cases], [e["id"] for e in expected])
        for case in cases:
            self.assertFalse({"description", "verdict", "must_identify", "must_not"} & case.keys())
        for expectation in expected:
            self.assertIn(expectation["verdict"], {"Ready", "Needs revision",
                                                   "Needs clarification", "Needs research"})
            self.assertTrue(expectation["must_identify"])
            self.assertTrue(expectation["must_not"])
