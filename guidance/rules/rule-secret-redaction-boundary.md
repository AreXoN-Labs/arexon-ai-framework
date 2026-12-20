---
name: rule-secret-redaction-boundary
description: "Keep sensitive values out of diagnostics and exported evidence."
license: MIT
---

# Keep sensitive values out of diagnostics and exported evidence.

## Activation

Apply when a touched boundary handles credentials or sensitive user data. Do not apply to collecting secrets merely to make a debug report more complete. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the sensitive fields already present in the authorized input and the minimum diagnostic facts required. Prefer identifiers, lengths or scoped digests where they answer the actual investigation question.

2. Apply redaction before logging or exporting, including error paths and nested structures. Hiding a secret in the final UI does not remove a copy already written to a trace or temporary report.

3. Use inert canaries to test the output boundary instead of real credentials. Check both normal and exceptional rendering because a parser or downstream error can echo an entire rejected payload.

4. Report the redaction scope and remaining unknown channels without claiming universal secret detection. Do not alter unrelated credential stores, access controls or system logging as an incidental code repair.

## Acceptance

- Tested diagnostics omit the supplied canary in the qualified paths.
- Sensitive-input access and residual logging uncertainty remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
