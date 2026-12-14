---
name: command-review-webhook-authentication
description: "Review webhook origin and replay handling at the incoming boundary."
license: MIT
---

# Review webhook origin and replay handling at the incoming boundary.

## Activation

Use when incoming webhook verification or acknowledgment behavior changes. Exclude sending external test events or inventing a signature protocol.

## Preparation

Prepare the task context with `./arexon command command-review-webhook-authentication "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify the existing provider protocol, signed bytes, timestamp and replay scope. Preserve the raw payload required for verification before parsing transformations.

2. Test valid, altered, stale and duplicate synthetic messages through the actual boundary. Reject failed origin checks before application effects and define acknowledgment for known repeats.

3. Inspect key rotation and uncertain partial-effect behavior using permitted fixtures. Keep real-provider transport qualification separate from local signature and idempotency tests.

## Acceptance

- Unauthenticated or altered messages cannot reach the protected effect.
- Replay acknowledgment and partial failures preserve the documented delivery contract.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
