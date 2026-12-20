---
name: specialist-tenant-isolation-review
description: "Review cross-tenant separation through identifiers, storage joins, caches and exports."
license: MIT
---

# Tenant Isolation Review

## Activation
- Use when a shared application serves distinct projects, accounts or tenants.
- Do not use for claiming process or OS isolation from an application tenant identifier.

## Procedure
1. Trace tenant identity from its authenticated or trusted-host source through resource lookup and effects. Determine which identifiers are globally unique and which require the tenant key to disambiguate them.
2. Inspect database relations, object paths, cache keys, search indexes and event handlers that can cross the boundary. An authorization check before a query does not repair a later join or cache entry missing the tenant dimension.
3. Build two synthetic tenants with deliberately overlapping local identifiers. Test reads, lists, updates, exports and stale cached responses, including revocation and project switching.
4. Verify that errors and metrics do not leak the other tenant's content or existence beyond the stated contract. Record exact application and backend scope; passing these fixtures does not prove containment against a compromised runtime or administrator. Keep unresolved asynchronous and external-copy paths visible.

## Acceptance
- Overlapping local IDs cannot return or mutate another tenant's synthetic records.
- Caches, exports and error paths retain the tenant boundary after switching or revocation.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
