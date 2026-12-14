---
name: specialist-angular-reactive-forms
description: "Keep Angular form controls and validation synchronized. Use when Angular reactive forms change control structures, validators or submitted values."
license: MIT
---

# Keep Angular form controls and validation synchronized

## Activation

Use when Angular reactive forms change control structures, validators or submitted values. Do not use for template-only UI work with no reactive-form ownership change.

## Procedure

1. Identify the FormGroup or FormArray owner and the difference between current value, raw value and disabled controls. Define which values the submission contract actually requires.

2. Add or replace controls without losing subscriptions or intended dirty/touched state. When validators change dynamically, update validity through the supported API rather than assuming a new function applies automatically.

3. Keep asynchronous validation results aligned with the current control value. Avoid side effects inside validators and define pending-state behavior before enabling a submission.

4. Exercise disabled fields, repeated array edits, invalid submission and a stale asynchronous validator response. Verify control state and emitted value changes through the real form API.

## Variant and failure path

Disabled controls are normally omitted from aggregate values, which may differ from the backend payload requirement. Choose value or getRawValue deliberately and test that choice rather than adding accidental missing-field defaults.

## Acceptance

- Submitted values match the declared contract including disabled and optional controls.
- Dynamic validation and asynchronous pending states cannot produce an apparently valid stale submission.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
