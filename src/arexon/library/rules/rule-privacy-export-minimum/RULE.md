---
name: rule-privacy-export-minimum
description: "Limit exported records to the data needed by the requested recipient task."
license: MIT
---

# Limit exported records to the data needed by the requested recipient task.

## Activation

Apply when a feature exports user or project information. Exclude collecting additional personal fields merely for a complete-looking report.

## Execution

Define the approved export purpose and recipient scope before selecting fields. Remove unnecessary raw content and hidden columns or metadata while retaining information required for accurate interpretation. Do not call a dataset anonymous solely because names were deleted.

## Verification

Inspect a small exported fixture including nested and hidden fields; residual identifiers and untested channels stay explicit.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
