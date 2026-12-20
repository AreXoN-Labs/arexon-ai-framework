---
name: specialist-form-error-messaging
description: "Write form validation messages that identify a problem and explain a feasible correction."
license: MIT
---

# Form Error Messaging

## Activation

Use when a form needs actionable field and submission error wording. The outcome is to write form validation messages that identify a problem and explain a feasible correction. Exclude implementing validation logic or exposing sensitive account existence details.

## Procedure

1. Inspect actual validation rules, field dependencies, submission behavior, and user-entered values. Separate missing input, invalid format, conflicting values, service failure, and permission problems.

2. Write messages that name the field or problem, preserve useful input, and show how to correct it. Explain format through an appropriate example without making a single example appear to be the only allowed value.

3. Plan message placement, summary links, focus behavior, and assistive-technology announcement with the interface owner. Avoid relying on color alone or repeating errors before a user has reasonably interacted.

4. Check sensitive cases for information disclosure and unavailable recovery actions. Test a valid correction, multiple simultaneous errors, and a server rejection so wording does not blame users for system failures.

## Acceptance

- Each actual validation failure has a precise, feasible correction and appropriate context.

- Messages cover combined and server-side failures while respecting privacy and accessible presentation.

## Provenance

Original AreXoN Labs procedure under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Catalog inclusion does not establish effectiveness, source equivalence, or permission for external actions.
