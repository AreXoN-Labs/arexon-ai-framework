---
name: template-ci-failure-triage-record
description: "Record a CI failure with the first discriminating observation."
license: MIT
---

# Record a CI failure with the first discriminating observation.

## Activation

Use when a failing check needs diagnosis without rerunning the whole pipeline blindly. Exclude weakening required tests or bypassing branch protection. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- run: {revision, job, environment, exact_failure, first_failed_step}.
- hypotheses: [{cause, supporting_observation, counterexample, next_permitted_check}].
- disposition: {owning_layer, fix_paths, retained_logs, targeted_regression, remaining_required_checks}.

1. Separate product failures from tool availability, configuration and infrastructure symptoms. Preserve the actual failed command and output before selecting a repair instead of inferring the cause from a familiar message.

2. Use the smallest new observation that could reject the leading explanation. After a substantive fix, bind rerun evidence to the changed revision and leave unrelated unexecuted requirements visible rather than manufacturing a green aggregate. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The record explains a failure through evidence or labels its cause unestablished.
- Retries and repaired checks preserve exact revision and acceptance scope.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
