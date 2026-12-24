# Agent Skills

Reusable, domain-independent procedures for AI coding and research agents.

Portable skill packages with independently runnable synthetic verification fixtures.
Feature-branch packages are review proposals, not merged releases. Review the selected
revision before installation; no installation is needed to list or validate packages.

## Scope

This library is for portable workflows such as investigation, testing,
verification, and contribution practices that remain useful across projects.
It is not a dump of an agent profile, personal memory, private infrastructure,
or session transcripts. New skills require researched, reviewable content.

Domain-specific material belongs in the matching specialist library:
- Factorio: [factorio-modding-skills](https://github.com/SirEdvin/factorio-modding-skills).
- Minecraft: [minecraft-modding-skills](https://github.com/SirEdvin/minecraft-modding-skills).

## Skills

| Package | Use when |
| --- | --- |
| [bounded-evidence-review](skills/bounded-evidence-review/SKILL.md) | Bounding JSON evidence and tool histories, or verifying input roots before parallel reads. |
| [intent-discovery](skills/intent-discovery/SKILL.md) | Clarifying a vague or shifting goal without turning exploration into an implementation request. |
| [lifecycle-safe-verification](skills/lifecycle-safe-verification/SKILL.md) | Planning deadline-safe handoffs, verifying human-review routing, isolating alternate Git indexes and preserving artifacts across teardown. |
| [openspec-readiness-review](skills/openspec-readiness-review/SKILL.md) | Reviewing intent, acceptance, feasibility and work coverage before implementing an OpenSpec change. |
| [owned-process-recovery](skills/owned-process-recovery/SKILL.md) | Diagnosing stalls or checking ownership before shutdown or retry, even for healthy test servers. |

## Layout

```text
skills/                  # Independent skills/<name>/SKILL.md packages
scripts/                 # Repository validator and synthetic regression tests
.github/workflows/       # Read-only validation CI
CONTRIBUTING.md           # Authoring, provenance, validation, and PR policy
LICENSE                  # MIT
```

Packages are discovered from their directories; no grouping manifest or release is required.

## Discovery and installation

From a checkout of the revision under review, list packages without installation:

```sh
npx --yes skills@1.7.2 add . --list --full-depth
```

This listing is tested against the package-bearing feature branch. Default-branch
remote discovery will not include proposed packages until a maintainer merges them.
For remote inspection after merge, set `SKILL_NAME` to `bounded-evidence-review`,
`intent-discovery`, `lifecycle-safe-verification`, `openspec-readiness-review`, or
`owned-process-recovery`. Inspect content and license, and choose the intended
agent/profile and installation scope; installation modifies that target.
The POSIX shell guards below prevent an unset package name from being used.

With [Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills):

```sh
hermes skills inspect "SirEdvin/agent-skills/skills/${SKILL_NAME:?Set SKILL_NAME to a published package}"
hermes skills install "SirEdvin/agent-skills/skills/${SKILL_NAME:?Set SKILL_NAME to a published package}"
```

Optional Hermes tap registration and discovery, once the catalog is populated
(registration changes local tap configuration):

```sh
hermes skills tap add SirEdvin/agent-skills
hermes skills search "${SKILL_NAME:?Set SKILL_NAME to a published package}"
```

With the [skills CLI](https://github.com/vercel-labs/skills), list before installing
and select an agent/scope interactively rather than installing to every agent:

```sh
npx skills add SirEdvin/agent-skills --list --full-depth
npx skills add SirEdvin/agent-skills --skill "${SKILL_NAME:?Set SKILL_NAME to a published package}"
```

Review the CLI version before executing downloaded tooling. Multi-file packages
must be installed from a repository package path, not a raw `SKILL.md` URL.
Local package discovery and synthetic fixtures are tested without installing skills.
Remote default-branch inspection and installation are not certified before merge.

CI also runs the package fixtures separately from the structural validator. To
reproduce those steps from a trusted checkout after the setup below:

```sh
.venv/bin/python -m unittest discover -s skills/bounded-evidence-review/scripts -p 'test_*.py' -v
.venv/bin/python -m unittest discover -s skills/lifecycle-safe-verification/scripts -p 'test_*.py' -v
.venv/bin/python -m unittest discover -s skills/owned-process-recovery/scripts -p 'test_*.py' -v
```

The repository tests check that the README catalog matches a nonempty library and
that the OpenSpec inputs and expectations have unique, matching IDs with no
answer labels in the worker inputs. The OpenSpec package has a separate
[agent evaluation protocol](skills/openspec-readiness-review/references/evaluation.md)
and synthetic input/expectation pairs. These require semantic review by an agent and
an evaluator; neither the structural validator nor CI runs that evaluation. The
package is advisory and does not install OpenSpec, implement changes or grant approval.

## Validate

Use Python 3.12 or newer. From the repository root, create an isolated environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s scripts -p 'test_*.py' -v
.venv/bin/python scripts/validate_skills.py
git diff --check
```

On Windows use `.venv\Scripts\python.exe` instead of `.venv/bin/python`.
If your shell injects `PYTHONPATH` or `PYTHONHOME`, unset them for these commands
so the environment cannot accidentally reuse unrelated installed dependencies.

An empty scaffold prints `OK: 0 skill packages (empty scaffold)` and succeeds.
When packages are added, the same command automatically validates every direct
package directory using pinned [skills-ref](https://pypi.org/project/skills-ref/)
and additional package-boundary checks. It rejects incomplete packages instead
of treating them as an empty repository. CI tests Python 3.12 and 3.14.

Structural validator checks cover frontmatter, naming, raw string metadata, symlinks, alternate
entrypoints, and package-local CommonMark links in Markdown files. They do not
execute skill scripts, test domain APIs, fetch external URLs, inspect raw HTML
or inline-code paths, validate anchor names, or perform a security audit.
See [CONTRIBUTING.md](CONTRIBUTING.md) for the exact authoring and review contract.

## Contributions and PR policy

The initial scaffold commit is the sole direct-to-default-branch bootstrap
exception. **All future improvements go through a feature branch and pull
request. Agents and automation must never merge PRs or enable auto-merge.**
A maintainer reviews evidence and explicitly decides whether to merge. This
policy is documented here; it is not a claim of configured branch protection.

Do not copy personal skills or publish private paths, secrets, account data,
or transcripts. Keep contributions portable, attributable, source-grounded,
and independently installable. Read [CONTRIBUTING.md](CONTRIBUTING.md) before
making changes.

## License and conventions

[MIT](LICENSE), matching the existing
[Minecraft skill library](https://github.com/SirEdvin/minecraft-modding-skills).
The `skills/<name>/SKILL.md` layout, portable metadata, package independence,
and PR-evidence conventions follow that public library. This repository starts
with newly authored scaffolding, not imported skill content. Dependencies retain
their own licenses; future third-party material needs explicit provenance and
compatible licensing.
