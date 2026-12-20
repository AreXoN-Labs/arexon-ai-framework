---
name: template-public-api-diff-matrix
description: "Record compatibility effects of a public API change by caller."
license: MIT
---

# Record compatibility effects of a public API change by caller.

## Activation

Use when a proposed interface diff affects supported consumers. Exclude equating unchanged method names with full behavioral compatibility. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- baseline: {api_revision, candidate_revision, supported_callers, compatibility_dimensions}.
- changes: [{symbol_or_route, old_behavior, new_behavior, affected_caller, migration}].
- evidence: {old_caller_case, new_caller_case, invalid_input_case, unsupported_dimensions}.

1. Fill rows for preconditions, ownership, defaults, errors and serialized representation where relevant. Identify source, binary and wire promises separately rather than marking one undifferentiated compatible checkbox.

2. Attach actual caller-shaped observations to consequential rows. A proposed shim or deprecation notice does not establish that the consumer successfully migrated. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Affected callers have explicit old and new behavior.
- Each compatibility conclusion has evidence or a visible unresolved test.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
