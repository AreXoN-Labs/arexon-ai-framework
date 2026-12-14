---
name: rule-shell-argument-data-boundary
description: "Keep untrusted process arguments separate from shell program text."
license: MIT
---

# Keep untrusted process arguments separate from shell program text.

## Activation

Apply when external values become process command arguments. Exclude shell expansion that is explicitly required and safely owned.

## Execution

Prefer a direct argument array through the existing process API. Quoting must match the actual shell when shell syntax is necessary; JSON string encoding is not shell escaping. Do not concatenate an input into a command string and infer safety from benign test data.

## Verification

Exercise inert arguments containing spaces and shell metacharacters; the owned fixture must receive them as data without another effect.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
