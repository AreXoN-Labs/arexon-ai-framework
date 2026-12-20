---
name: specialist-django-form-workflows
description: "Preserve Django form validation and commit behavior. Use when Django forms, formsets or ModelForms implement a user editing workflow."
license: MIT
---

# Preserve Django form validation and commit behavior

## Activation

Use when Django forms, formsets or ModelForms implement a user editing workflow. Do not use for replacing an established UI framework or bypassing model validation for convenience.

## Procedure

1. Identify bound versus unbound form states and the authoritative source of initial values. Keep a redisplayed invalid submission attached to the submitted values instead of overwriting them with fresh model defaults.

2. Define field, cross-field and model validation responsibilities. Use cleaned_data only after valid validation and ensure optional values do not become fabricated defaults during partial edits.

3. Trace save(commit=False), many-to-many persistence and formset deletion handling. Keep the final commit boundary explicit so a valid parent does not imply every related edit was saved successfully.

4. Exercise invalid fields, duplicate formset rows and a failure while saving related records. Verify field errors, preserved input and actual stored changes through the supported request workflow.

## Variant and failure path

A formset management form is part of the submitted contract. Missing or inconsistent management data must fail clearly rather than being interpreted as an intentionally empty set that deletes existing related items.

## Acceptance

- Invalid submissions preserve entered values and display the relevant validation errors.
- Parent, related edits and deletion cases follow the declared commit behavior without accidental empty-set replacement.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
