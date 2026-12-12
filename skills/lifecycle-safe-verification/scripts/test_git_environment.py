"""Synthetic Git environment fixtures; never operate on a real checkout."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SELECTORS = (
    "GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
)


def checkout_environment(parent):
    child = parent.copy()
    for key in SELECTORS:
        child.pop(key, None)
    return child


@unittest.skipUnless(shutil.which("git"), "Git is required")
class GitEnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="git-env-fixture-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        # Isolate test configuration too; this is broader than the documented
        # targeted selector cleanup and is only for our disposable fixture.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update({
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0",
        })
        self.repo = self.root / "source"
        self.control = self.root / "control"
        self.git(self.root, "init", "--quiet", str(self.repo))
        (self.repo / "tracked.txt").write_text("synthetic content\n", encoding="utf-8")
        self.git(self.repo, "add", "tracked.txt")
        self.git(self.repo, "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "fixture")
        self.git(self.root, "clone", "--quiet", "--no-hardlinks", str(self.repo), str(self.control))
        self.index = self.root / "private.index"
        self.before = {r: ((r / ".git/index").read_bytes(), (r / "tracked.txt").read_bytes())
                       for r in (self.repo, self.control)}

    def git(self, repo, *args, env=None):
        return subprocess.run(
            ["git", "-C", str(repo), *args], cwd=self.root,
            env=self.env if env is None else env, text=True,
            capture_output=True, check=True,
        ).stdout

    def assert_ordinary_unchanged(self):
        for repo, (index, content) in self.before.items():
            self.assertEqual((repo / ".git/index").read_bytes(), index)
            self.assertEqual((repo / "tracked.txt").read_bytes(), content)
            self.assertEqual(self.git(repo, "diff", "--cached", "--name-status", "HEAD"), "")
            self.assertEqual(self.git(repo, "diff", "--name-status"), "")

    def test_inherited_index_overrides_git_C_and_child_cleanup_recovers(self):
        leaked = dict(self.env, GIT_INDEX_FILE=str(self.index))
        self.git(self.repo, "read-tree", "--empty", env=leaked)
        # -C points at a different clean clone, but the inherited empty index
        # makes its committed file look deleted from the staging area.
        self.assertEqual(self.git(self.control, "diff", "--cached", "--name-status", "HEAD",
                                  env=leaked), "D\ttracked.txt\n")
        clean = checkout_environment(leaked)
        self.assertEqual(self.git(self.control, "diff", "--cached", "--name-status", "HEAD",
                                  env=clean), "")
        self.assertEqual(leaked["GIT_INDEX_FILE"], str(self.index))
        self.assert_ordinary_unchanged()

    def test_child_selector_cleanup_preserves_parent_and_unrelated_values(self):
        parent = dict(self.env, **{key: "synthetic-override" for key in SELECTORS})
        parent["FIXTURE_UNRELATED"] = "keep"
        snapshot = parent.copy()
        child = checkout_environment(parent)
        self.assertEqual(parent, snapshot)
        self.assertFalse(set(SELECTORS) & child.keys())
        self.assertEqual(child["FIXTURE_UNRELATED"], "keep")

    @unittest.skipUnless(shutil.which("sh"), "POSIX shell is required for shell fixture")
    def test_documented_subshell_does_not_export_into_parent(self):
        reference = Path(__file__).resolve().parents[1] / "references/git-verification-environment.md"
        block = reference.read_text(encoding="utf-8").split("```sh\n", 1)[1].split("```", 1)[0]
        shell = 'repo="$1"; index="$2"\n' + block + '\n' + (
            'test "${GIT_INDEX_FILE+x}" != x || exit 9\n'
            'git -C "$repo" diff --cached --exit-code HEAD\n'
        )
        subprocess.run(["sh", "-eu", "-c", shell, "fixture", str(self.repo), str(self.index)],
                       cwd=self.root, env=self.env, check=True, capture_output=True, text=True)
        self.assertTrue(self.index.is_file())
        self.assert_ordinary_unchanged()

    def test_failed_verification_raises_before_success_can_be_claimed(self):
        with self.assertRaises(subprocess.CalledProcessError) as caught:
            self.git(self.repo, "rev-parse", "--verify", "refs/heads/does-not-exist")
        self.assertNotEqual(caught.exception.returncode, 0)
        self.assert_ordinary_unchanged()


if __name__ == "__main__":
    unittest.main()
