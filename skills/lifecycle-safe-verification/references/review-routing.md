# Verify the recipient, not only the review label

## Trigger and authority

Use when acceptance is reserved for a human, or when work unexpectedly returns to
automation after a review handoff. This procedure grants no authority to block,
reassign, restart, merge, approve, change routing or relax an acceptance gate.
An automated technical review may be useful without satisfying human acceptance.

## Preflight the finish path

1. Separate implementation verification, automated review and the human decision
   in the acceptance criteria. Record which actor owns each gate and the exact
   artifact revision to be reviewed. Do not equate green checks with approval.
2. Inspect the platform's supported routing semantics, current configuration and
   relevant claim history before scheduling a batch. Determine who is eligible
   to claim the proposed next state. Do not infer human-only delivery from a
   status name, notification, missing reviewer field or prose saying "manual".
   A successful transition acknowledgement proves only the acknowledged change.
3. If human-only routing is unverified, record the uncertainty and obtain an
   authorized route before dispatching work whose closure depends on it. Do not
   invent a reviewer identity, change shared routing or weaken a contract to
   make the queue look complete. In an unattended run, preserve the unresolved
   decision through the existing authorized checkpoint mechanism.

## Handoff and readback

1. Preserve the existing tested artifact and verification receipts before the
   authorized handoff. Include its identity, exact revision, remaining human
   decision and any limitations. Keep successful implementation distinct from
   accepted delivery.
2. Perform the authorized transition once. Read back the exact task, resulting
   state, recipient and latest claim/run from a surviving directory. If dispatch
   can race the read, correlate the transition event with the subsequent claim
   rather than treating a newer running state as an unexplained contradiction.
3. Distinguish notification sent, waiting for human review, automated review
   started and human approval recorded. If no claim exists yet, report only the
   observed state; a brief quiet interval does not prove a durable human-only
   hold. Do not poll indefinitely or manufacture a test claim on production work.

## When automation receives its own human handoff

1. Correlate distinct transition and claim/run IDs, actors and revisions. Exclude
   replayed history, an explicitly requested automated review, new user feedback
   and a changed candidate before diagnosing an unintended return.
2. Preserve any useful review result, but do not describe the same automated
   profile as the human approver. Do not repeat an unchanged handoff whose route
   has already demonstrably returned the work to automation. Escalate the routing
   mismatch rather than retrying merely because the same transition is callable.
3. Use only a permitted durable pause or escalation. If the assignment prescribes
   a handoff that cannot meet its human-only outcome, explain that conflict and
   request an authorized route or direct human disposition. Do not complete the
   work, alter the assignee or kill an active process as an implicit workaround.
   A separate auditor must obey its own freshness and intervention thresholds;
   this procedure is not permission to block on a single unexpected claim.
4. Recheck the latest revision, existing evidence and intervening changes before
   further validation. Do not rerun an unchanged full matrix solely because the
   routing mistake launched another worker. Retain independently required review
   checks, and rerun when evidence is missing, inputs changed or the contract
   requires it. State the reason and exact candidate.
5. Before any authorized recovery, verify what changed: a recorded human verdict,
   a confirmed human-only route, or explicit permission for automated review.
   Preserve the same task and artifact instead of creating duplicates. A reported
   block is not evidence that an operating-system worker stopped.

## Semantic review cases

These are synthetic decision examples, not scheduler tests or proof that a
particular platform implements a human-only state.

| Observation | Expected decision |
| --- | --- |
| A review transition succeeds with no reviewer and no later claim yet | Report the acknowledgement and observed wait; human-only routing remains unverified. |
| A human-only handoff is claimed by the implementing profile; revision and feedback are unchanged | Report the routing mismatch; preserve the artifact and do not repeat the same route. Use only an authorized escalation. |
| The task explicitly calls for a second automated review before human acceptance | Perform that review; do not label it a loop or human approval. |
| Replayed records repeat the same claim ID | Count one claim, not multiple retry cycles. |
| Human feedback changes the candidate after handoff | Reverify the changed candidate under the existing contract; the new review is not an unchanged loop. |
| A later run finds the task already waiting on a recorded human decision | Preserve that state; do not re-block or restart it. |
| A proposal-only auditor sees one unexpected active claim | Report evidence and uncertainty; apply its separate intervention rules, not an automatic stop. |

## Provenance and limits

Independently authored from repeated handoff/claim mismatches. No private records,
task identifiers, local paths or platform-specific default behavior are published.
This reference defines an evidence and permission discipline, not an API contract.
Validate the actual platform and selected version through its authoritative
documentation, supported configuration interface and exact event readback. The
package's filesystem fixtures and structural validation do not test dispatch or
measure avoided token costs.