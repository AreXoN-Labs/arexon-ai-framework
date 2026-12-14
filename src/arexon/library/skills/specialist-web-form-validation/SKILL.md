---
name: specialist-web-form-validation
description: "Make browser form validation support real completion. Use when web forms change field errors, submission state or asynchronous checks."
license: MIT
---

# Make browser form validation support real completion

## Activation

Use when web forms change field errors, submission state or asynchronous checks. Do not use for adding a validation library when native controls and existing handlers suffice.

## Procedure

1. Identify field ownership, native form semantics and the authoritative server validation boundary. Keep client validation helpful without assuming it replaces the actual operation input checks.

2. Define when errors appear and how they relate to specific fields. Preserve submitted values after rejection and keep optional empty input distinct from invalid nonempty input.

3. Prevent duplicate submissions while the same operation is pending using the existing request identity. Do not trap a form permanently in loading state after cancellation or an unrecognized server response.

4. Exercise keyboard submission, focus after error, slow responses and repeated clicks. Check that all required fields and error messages remain reachable rather than only testing validator helper functions.

## Variant and failure path

An asynchronous field check can finish after the user edits the field again. Apply its result only to the value it checked, and keep final submission tied to the current complete form state.

## Acceptance

- Users can correct errors and submit successfully without losing their current input.
- Pending and stale validation results cannot authorize an invalid or duplicate operation.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
