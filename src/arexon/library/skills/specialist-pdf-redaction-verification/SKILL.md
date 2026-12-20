---
name: specialist-pdf-redaction-verification
description: "Verify that a PDF redaction removes recoverable sensitive content."
license: MIT
---

# Verify that a PDF redaction removes recoverable sensitive content.

## Activation

Use when a permitted document sanitization requires irreversible removal. Do not use for using a black overlay or crop as evidence that content was deleted. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Define the authorized redaction regions and sensitive strings without placing actual secrets in public logs. Distinguish removal of visible content from retention obligations for the original document.

2. Use the available tool's actual redaction operation rather than drawing a shape. Check annotations, hidden layers, attachments and metadata within the agreed sanitization scope.

3. Inspect the resulting file through independent text extraction and rendered review when available. Search variants of the removed text, but do not claim a negative string search proves every forensic avenue closed.

4. Check that adjacent required information remains readable and the output opens normally. Deliver the candidate and exact checks; if recoverability cannot be assessed, keep redaction assurance unresolved.

## Acceptance

- Redacted content is absent from the qualified extraction and inspection paths.
- An overlay-only or untested sanitization is never reported as verified removal.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
