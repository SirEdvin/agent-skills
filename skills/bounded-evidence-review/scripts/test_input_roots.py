"""Synthetic filesystem examples; no agent tools, user workspaces or remotes."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def preflight(root, expected_identity, names):
    """Fixture-only example: validate identity and all inputs before reading rows."""
    root = Path(root)
    if not root.is_absolute():
        raise ValueError("An independently established absolute root is required")
    root = root.resolve(strict=True)

    def anchored(name):
        path = Path(name)
        resolved = (root / path).resolve()
        if path.anchor or ".." in path.parts or not resolved.is_relative_to(root):
            raise ValueError("Manifest path must stay inside the verified root")
        return resolved

    if anchored("identity.txt").read_text() != expected_identity:
        raise ValueError("Wrong evidence identity")
    paths = [anchored(name) for name in names]
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError(", ".join(missing))
    return paths


class InputRootTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="evidence-roots-")
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name).resolve()
        self.root = self.parent / "checkout"
        self.root.mkdir()
        (self.root / "identity.txt").write_text("selected-snapshot")
        for name in ("one.json", "two.json"):
            (self.root / name).write_text(json.dumps({"source": name}))

    def test_relative_prefix_fails_after_root_change(self):
        # The same relative path has a different meaning after a persistent cd.
        code = (
            "import os; from pathlib import Path; "
            "assert Path('checkout/one.json').is_file(); "
            "os.chdir('checkout'); Path('checkout/one.json').read_text()"
        )
        result = subprocess.run(
            [sys.executable, "-c", code], cwd=self.parent,
            capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FileNotFoundError", result.stderr)
        self.assertTrue((self.root / "one.json").is_file())

    def test_absolute_inputs_survive_child_cwd_change(self):
        paths = preflight(self.root, "selected-snapshot", ["one.json", "two.json"])
        code = (
            "import json, os, sys; from pathlib import Path; "
            "os.chdir('checkout'); "
            "print(json.dumps([json.loads(Path(p).read_text()) for p in sys.argv[1:]]))"
        )
        result = subprocess.run(
            [sys.executable, "-c", code, *map(str, paths)], cwd=self.parent,
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(result.stdout),
                         [{"source": "one.json"}, {"source": "two.json"}])

    def test_same_filename_in_wrong_root_is_not_identity(self):
        other = self.parent / "other"
        other.mkdir()
        (other / "identity.txt").write_text("different-snapshot")
        (other / "one.json").write_text('{"source": "wrong"}')
        with self.assertRaisesRegex(ValueError, "Wrong evidence identity"):
            preflight(other, "selected-snapshot", ["one.json"])
        with self.assertRaisesRegex(ValueError, "absolute root"):
            preflight(Path("checkout"), "selected-snapshot", ["one.json"])

    def test_missing_manifest_input_stops_before_batch(self):
        dispatched = []
        with self.assertRaisesRegex(FileNotFoundError, "missing.json"):
            paths = preflight(self.root, "selected-snapshot",
                              ["one.json", "missing.json", "two.json"])
            dispatched.extend(paths)
        self.assertEqual(dispatched, [])

    def test_manifest_paths_stay_inside_root(self):
        outside = self.parent / "outside.json"
        outside.touch()
        for entry in (outside, "../outside.json", self.root / "one.json"):
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                preflight(self.root, "selected-snapshot", [entry])

    def test_reject_escaping_symlink(self):
        outside = self.parent / "outside.json"
        outside.touch()
        (self.root / "link.json").symlink_to(outside)
        with self.assertRaises(ValueError):
            preflight(self.root, "selected-snapshot", ["link.json"])


if __name__ == "__main__":
    unittest.main()
