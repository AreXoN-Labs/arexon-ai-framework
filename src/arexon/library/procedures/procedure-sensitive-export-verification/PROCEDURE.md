---
name: procedure-sensitive-export-verification
description: "Verify a user-data export against its intended disclosure boundary."
license: MIT
---

# Verify a user-data export against its intended disclosure boundary.

## Activation

Use when an authorized export may include incidental sensitive fields. Exclude sending data or declaring complete anonymization from a finite scan. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Define the recipient, permitted fields and purpose from the actual task. Distinguish deletion, redaction and pseudonymization before transforming the supplied data.

2. Use an available supported exporter to create a separate owned candidate. Minimize unnecessary fields and handle nested records, attachments and metadata within the agreed scope without altering original inputs.

3. Exercise the export with inert sensitive markers and independently parse the candidate. Verify required values remain useful and check error or partial-export paths for unexpected raw payload disclosure.

4. Reconcile the exported population and unresolved sensitivity risks before any separately authorized delivery. Preserve unknown external copies or reidentification risk rather than claiming that a passing local scan makes all data anonymous.

## Acceptance

- The candidate contains the required authorized information and excludes tested forbidden markers.
- Delivery and broader anonymity assurance remain separate from local export validation.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
