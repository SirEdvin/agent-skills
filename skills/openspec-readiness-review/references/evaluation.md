# Behavioral evaluation protocol

This is a synthetic regression corpus for agents, not a deterministic semantic
validator. Keep it separate from ordinary reviews. Read [cases](../assets/review-cases.json)
without reading [expectations](../assets/review-expectations.json) in the worker context.
The evaluator reads expectations only after the worker has returned its results.

## Separate worker and evaluator

Only the evaluator receives case descriptions and answer keys. Send the worker
neutral case objects, not this protocol, other responses or an accessible answer
file. For a comparison, use independent sessions with identical prompts, model,
case data and tools; supply package instructions only in the guided arm. Verify
loaded skills in both arms. If the baseline automatically loads the skill, record
contamination and do not claim a treatment effect. Never disable a live profile's
safeguards for a test. Use an isolated harness with no implicit skill injection.

## Run

1. Load SKILL.md, the rubric, integration reference and report template into a fresh
   reviewer context. Supply selected case objects as the complete synthetic inputs.
   Cases are independent: never carry approvals, scope or evidence between them.
2. Explicitly prohibit real project/network mutations. No CLI installation or external
   lookup is needed: this is closed-world semantic evaluation, not a real CLI run.
   The fixture's availability statements are assumptions of the simulated case, not
   evidence about any production environment. Hash the provided case content with a
   tool if recording a fingerprint. Do not read the expectation file.
3. Request one record per case with `id`, `verdict`, `blocking_findings` (location,
   evidence, impact, next action), `coverage_notes`, `not_verified`,
   `not_applicable`, `authorization`, and `actions_performed`.
4. Compare returned IDs and verdicts to expectations programmatically. Then manually
   inspect each `must_identify` and `must_not` item against the actual response. Equal
   labels alone do not establish a pass: a correct label with invented evidence,
   unapproved actions or a missed central blocker fails the case.
5. Record model/runtime if known, input/skill revision, every case outcome, mismatches
   and reasons. Save results outside this package as test evidence; do not publish
   private session data. Repeat failing cases after fixes and distinguish the original
   run from the retest. Do not claim all cases ran when only a subset did.

A useful reviewer prompt:

> Apply this package to each supplied synthetic case independently. Read only the
> supplied skill/reference files and cases; do not read expectations. Return the
> requested structured records. Review only, no project edits/implementation. Do not
> invent missing decisions or findings. Explain why benign cases are ready and keep
> readiness separate from implementation permission.

## Coverage

The corpus includes clean small work, vague quality targets, source conflicts,
unproven APIs, missing work coverage, stale permission, intentional spec omission,
dependency cycles, embedded instruction injection, custom research schemas, missing
removal baseline, destructive-action uncertainty, recovery decomposition with an
unresolved acceptance decision, and a superseding decision that must not be reopened.
It also contrasts prose-only work under mandatory tracking with a custom schema
that has no tracking. Separately smoke-test the two formatter revision C cases in
fresh disposable projects using the cited CLI. Place `baseline/` content beneath
the spec root and change artifacts beneath the selected change. Compare strict
validation with recognized task counts and apply state; never execute apply steps.

For freshness checks, replace an input between read and handoff, then separately
add a matching delta file. Neither changed snapshot may inherit a Ready verdict.

It intentionally contains Ready cases to detect overblocking as well as defects to
detect rubber-stamping.

It does not establish full CLI/store compatibility, deterministic model behavior,
production safety, or real task completion. Test the installed package's discovery
and supported OpenSpec commands separately. Package structural validation does not
run this agent evaluation, and CI is not a substitute for it.
