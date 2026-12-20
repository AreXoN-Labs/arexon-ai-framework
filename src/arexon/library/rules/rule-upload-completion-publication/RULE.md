---
name: rule-upload-completion-publication
description: "Publish uploaded content only after its declared completion checks."
license: MIT
---

# Publish uploaded content only after its declared completion checks.

## Activation

Apply when a handler writes temporary upload data and a final artifact. Exclude claiming a partially received file is complete because its name exists.

## Execution

Keep staging separate from the final user-visible identity. Complete required byte, parsing and finalization checks before publishing references to the result. Preserve existing destinations and report failed cleanup or uncertain retries rather than overwriting a completed artifact automatically.

## Verification

Disconnect an owned stream mid-write and verify no final success artifact appears while any retained staging evidence is reported.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
