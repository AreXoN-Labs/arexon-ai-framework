---
name: rule-illegal-state-transition
description: "Reject undefined state transitions before their effect starts."
license: MIT
---

# Reject undefined state transitions before their effect starts.

## Activation

Apply when a workflow state controls which effect may execute next. Exclude adding state machines to a stateless calculation.

## Execution

Write the supported transition and its preconditions at the actual owner. Avoid allowing any terminal state to return to running because a generic update helper accepts arbitrary labels. Keep exceptional interruption and partial effects represented rather than forging a normal terminal transition.

## Verification

Exercise an invalid transition and a repeated terminal observation; neither may trigger another protected effect.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
