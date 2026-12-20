---
name: specialist-log-redaction-testing
description: "Verify redaction and bounded diagnostics across structured logs, exceptions and exports."
license: MIT
---

# Log Redaction Testing

## Activation
- Use when a component may emit sensitive payloads or credential references in diagnostics.
- Do not use for certifying all secrecy from a finite regular-expression scan.

## Procedure
1. Identify logging sinks, formatting layers and export paths before choosing test canaries. Distinguish permitted opaque references from raw values, and include nested structured fields rather than inspecting only rendered message strings.
2. Create synthetic sensitive markers in inputs, headers, exceptions and callback results. Exercise success, rejection, timeout and partial-failure paths where different formatting code may run.
3. Inspect actual emitted artifacts within the authorized fixture scope. Preserve useful operation IDs and error categories while excluding raw markers; redaction that removes all diagnostic meaning is not an adequate repair.
4. Test truncation, Unicode and repeated encoding so a bounded log cannot expose a secret through its fallback path. Record which sinks were observed and which remained unavailable. Do not print suspected real secrets while reporting a finding, and do not treat absent canaries as proof that every sensitive value is detectable.

## Acceptance
- Synthetic sensitive markers are absent from all observed success and failure artifacts.
- Diagnostics retain actionable safe categories, with finite coverage and unobserved sinks explicit.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
