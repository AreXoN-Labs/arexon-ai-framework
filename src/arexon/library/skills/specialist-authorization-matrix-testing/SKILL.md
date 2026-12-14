---
name: specialist-authorization-matrix-testing
description: "Test an explicit actor/action/resource authorization matrix with default-deny cases."
license: MIT
---

# Authorization Matrix Testing

## Activation
- Use when an application exposes permission-controlled resources or actions.
- Do not use for treating identity labels or imported permission JSON as live authority.

## Procedure
1. List the actual actor source, action vocabulary, resource ownership and contextual conditions used by the policy. Separate authentication, authorization and lower-level platform enforcement rather than crediting one layer with all three.
2. Create a matrix of permitted and denied cases before changing implementation. Include same-role different-owner resources, revoked grants, unknown actions and stale payload or configuration bindings.
3. Exercise the real authorization seam using synthetic identities and resources. Verify both direct access and derived paths such as listing, export, caches and background callbacks; protecting only the obvious mutation endpoint leaves incomplete coverage.
4. Check that failure categories are useful without disclosing protected values. Re-evaluate authorization after consequential scope changes and before effects where required. A well-formed or historically approved record must not mint a current grant, and missing policy evidence cannot become an implicit allow.

## Acceptance
- Positive and negative matrix fixtures exercise direct and derived access paths.
- Revocation, stale context and self-reported authority cannot preserve unauthorized access.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
