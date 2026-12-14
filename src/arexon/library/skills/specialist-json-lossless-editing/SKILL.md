---
name: specialist-json-lossless-editing
description: "Edit JSON without losing numeric or unknown-field meaning."
license: MIT
---

# Edit JSON without losing numeric or unknown-field meaning.

## Activation

Use when a JSON document needs a targeted structural change. Do not use for reformatting or coercing data whose exact representation must be retained. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Clarify whether the requirement preserves semantic values, numeric precision or exact original bytes. Ordinary parse-and-serialize editing cannot promise all three for every document.

2. Use the existing parser's actual number and duplicate-key behavior. Detect ambiguous duplicate members and oversized or deeply nested input before making a change that appears deterministic.

3. Modify only the intended path and preserve unknown fields unless the declared schema explicitly rejects them. Keep absent, null, false and zero distinct in both the edit and verification.

4. Reparse the candidate independently where available and compare untouched values. If exact lexical preservation is required but the editor cannot support it, stop short of claiming a lossless conversion and explain the remaining representation difference.

## Acceptance

- The intended structural change occurs without unintended value coercion.
- Precision, duplicate-key and lexical-preservation limits are explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
