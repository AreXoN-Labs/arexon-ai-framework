---
name: rule-accessible-name-purpose
description: "Give an interactive control a name that communicates its actual action."
license: MIT
---

# Give an interactive control a name that communicates its actual action.

## Activation

Apply when custom controls or icon buttons lack useful accessible names. Exclude claiming broad accessibility compliance from labels alone.

## Execution

Prefer meaningful native controls and name them from the user action, not an internal icon identifier. Keep visible and accessible names coherent and preserve separate actions rather than merging them into one unlabeled region. Dynamic state must remain understandable through the supported assistive path.

## Verification

Inspect the available accessibility tree and exercise one required action where possible; source labels alone do not prove screen-reader usability.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
