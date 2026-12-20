---
name: specialist-pdf-form-filling
description: "Fill and validate PDF forms without losing submitted values."
license: MIT
---

# Fill and validate PDF forms without losing submitted values.

## Activation

Use when an authorized PDF form requires supplied field values. Do not use for guessing missing personal data or signing on another person's behalf. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inventory actual interactive fields and distinguish them from drawn blank lines. Record field names, types, choice values and any required formatting from the supplied form.

2. Map supplied values explicitly, preserving zero, false and intentionally empty entries. Do not execute embedded scripts or assume a display label is the internal export value.

3. Write a separate candidate using available approved tooling. Inspect both stored values and generated appearances because a field can contain data yet render blank in another viewer.

4. Reopen the candidate and compare required fields with the input mapping. Flatten only when requested and after considering whether users still need editability or assistive semantics; signatures require their own authorized process.

## Acceptance

- Stored and visible values match the authorized input mapping.
- Unsupported signatures, calculations or flattening consequences are disclosed.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
