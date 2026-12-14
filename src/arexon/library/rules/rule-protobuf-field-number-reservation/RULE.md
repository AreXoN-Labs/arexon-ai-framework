---
name: rule-protobuf-field-number-reservation
description: "Preserve removed protobuf field identities during schema evolution."
license: MIT
---

# Preserve removed protobuf field identities during schema evolution.

## Activation

Apply when protobuf message fields are removed or repurposed. Exclude assuming matching field names imply compatible wire data.

## Execution

Keep removed field numbers and relevant names reserved under the existing schema policy. Never reuse a number for an unrelated meaning because new generated clients compile. Distinguish presence/default changes and source compatibility from what old wire readers actually interpret.

## Verification

Exercise a supported old/new payload pair or inspect the exact descriptor evolution; unexecuted generated-client behavior remains explicit.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
