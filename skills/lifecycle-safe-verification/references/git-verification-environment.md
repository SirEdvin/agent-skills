# Isolate Git verification environments

## Trigger

Use when preserving a patch with an alternate index, verifying it in a control
checkout, or reading repository state after a handoff. Shell-backed execution tools
may preserve exported variables between calls. `git -C <checkout>` changes directory;
it does not cancel `GIT_INDEX_FILE`, `GIT_DIR`, or other inherited Git overrides.
A clean checkout can consequently appear staged or dirty against an unrelated index.
Do not repair, reset, or clean the checkout based on that observation alone.

## Procedure

1. Establish the intended checkout and its expected base. Select an explicit stable
   tool working directory and absolute paths, rather than chaining relative `cd`
   operations across calls. Inspect the presence of repository-selection overrides
   without dumping the entire environment or credentials.
2. Scope temporary overrides to one subprocess or a subshell. For several commands,
   use a subshell with explicit failure propagation; never export a temporary index
   into the persistent parent shell and rely on a later cleanup call.
3. For an ordinary-checkout readback, create a child environment without the accidental
   overrides: `GIT_INDEX_FILE`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`,
   `GIT_OBJECT_DIRECTORY`, and `GIT_ALTERNATE_OBJECT_DIRECTORIES`. This is a targeted
   repository-selection check, not a complete environment sandbox. First determine
   whether the repository intentionally requires any override, such as an alternate
   object database; preserve that documented configuration rather than stripping it
   blindly. Do not remove authentication, PATH, or unrelated settings.
4. Check the resolved top-level, Git directory and index path before comparing status
   or trees. Verify both the expected private-index result and the unchanged ordinary
   checkout. If they disagree, inspect the environment and selected base before
   attributing modifications to another worker or reapplying a patch.
5. A failed assertion invalidates that verification, even if a later `echo` makes the
   wrapper exit zero. Stop the dependent chain and preserve the original error;
   rerun the focused check in the correct environment before declaring success.

## Scoped shell pattern

Use only inside an authorized disposable repository. Set `repo` and `index` to
absolute paths; the new index path must not already be an empty `mktemp` file, because
Git expects a valid index or an absent path. A file name inside a fresh temporary
**directory** avoids this issue. Use a private directory with no concurrent writers:
the existence check is not an atomic reservation. Explicitly propagate failures even
when the surrounding shell uses the block as a condition, where `set -e` may not fire.

```sh
(
    set -eu
    : "${repo:?Set the disposable repository path}"
    : "${index:?Set an absent private index path}"
    case "$repo" in /*) ;; *) exit 2 ;; esac
    case "$index" in /*) ;; *) exit 2 ;; esac
    if [ -e "$index" ] || [ -L "$index" ]; then
        printf '%s\n' 'Refusing to overwrite an existing index or link' >&2
        exit 2
    fi
    unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR
    unset GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES
    export GIT_INDEX_FILE="$index"
    git -C "$repo" read-tree HEAD || exit $?
    git -C "$repo" diff --cached --exit-code HEAD
)
```

This does not change the parent's environment. It also does not cure an override
already leaked into that parent: run subsequent ordinary-checkout readback in a
separate subshell with the relevant overrides explicitly unset. In Python, copy the
environment, remove only the established accidental selectors, and pass it with
`subprocess.run(..., env=child_env, cwd=stable_path, check=True)`.

An alternate index is **not** a read-only repository sandbox. Commands such as
`git apply --cached` and `git write-tree` can add objects to the selected object
database. Use a task-owned disposable clone when such writes are required; do not
claim the primary repository was untouched merely because its ordinary index is
unchanged. Never use reset/clean as an environment-diagnosis shortcut.

## Verification and limits

The package's [synthetic regression tests](../scripts/test_git_environment.py) create
only temporary repositories. They demonstrate an inherited alternate index producing
a false staged deletion in a second clean checkout despite `git -C`, prove a copied
child environment restores correct readback, check ordinary index/worktree bytes,
and exercise the subshell pattern without changing the parent. They do not model an
agent execution backend, scheduler, authentication, or every Git environment variable.
The shell fixture skips when a POSIX `sh` is unavailable; Python fixtures still run.

Run from the installed package directory:

```sh
python -m unittest discover -s scripts -p 'test_*.py' -v
```

## Sources and provenance

Independently authored guidance from recurring verification failures; no private
transcripts, paths or project identifiers are included. Technical behavior is grounded
in Git's [`-C` and environment-variable documentation](https://git-scm.com/docs/git),
[`read-tree` manual](https://git-scm.com/docs/git-read-tree), and Python's
[`subprocess` environment and return-code contract](https://docs.python.org/3/library/subprocess.html).
The fixtures were exercised with Git 2.43.0 and Python 3.14; they use no remote API.
