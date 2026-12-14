---
name: rule-parameter-case-accounting
description: "Preserve every required parameterized case in result accounting."
license: MIT
---

# Preserve every required parameterized case in result accounting.

## Activation

Apply when a table of required cases drives execution. Exclude counting many repeated examples as independent acceptance criteria.

## Execution

Give cases stable identities and detect duplicate or missing IDs before running. Report errors and unexecuted rows even when another row raises early. A successful outer test cannot stand in for every original table entry if iteration stopped before completing the required set.

## Verification

Use a failing middle case and verify later cases remain visible as executed or not run, never silently absent.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
