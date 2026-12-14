---
name: specialist-secure-serialization-boundary
description: "Keep imported serialized data from constructing executable objects or restoring authority."
license: MIT
---

# Secure Serialization Boundary

## Activation
- Use when an application accepts JSON, binary records or serialized state at a trust boundary.
- Do not use for loading arbitrary executable serializers as a convenience for interchange.

## Procedure
1. Define the supported data model and its size, nesting and numeric limits. Specify duplicate-key, encoding and unknown-field behavior instead of relying on parser defaults that may differ across components.
2. Trace deserialization through object construction, callbacks and effect APIs. Imported class names, status fields or historical receipts must remain data; they cannot select code, mint a process-local capability or declare current authorization.
3. Exercise malformed, oversized, deeply nested and conflicting representations using inert fixtures. Compare what the validator accepts with what the consumer actually interprets, including any reserialization or canonical-digest step.
4. Test corruption and version mismatch without weakening validation to restore compatibility silently. Report the exact supported subset and unavailable migrations. A matching checksum proves the encoded content's identity under its format, not a publisher's trustworthiness or the truth of a success claim.

## Acceptance
- Parser and consumer agree on the closed supported representation and reject ambiguous boundary cases.
- Imported records cannot activate code or reconstruct live authority from serialized metadata.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
