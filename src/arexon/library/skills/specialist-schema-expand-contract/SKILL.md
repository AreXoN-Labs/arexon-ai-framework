---
name: specialist-schema-expand-contract
description: "Plan a staged database schema change across mixed application versions without premature removal."
license: MIT
---

# Schema Expand Contract

## Activation
- Use when old and new application versions must coexist during a schema migration.
- Do not use for rewriting exported dataset formats without application/database rollout coupling.

## Procedure
1. Map which deployed application versions read and write each affected field. Separate the additive compatibility phase, data backfill and destructive removal phase rather than bundling them into one irreversible release.
2. Define how old and new representations stay consistent during overlap. Test dual-write failures, partially backfilled rows and consumers that still use the old shape; a new nullable column alone does not establish semantic compatibility.
3. Use owned, resumable backfill units with reconciliation counts and expected-version checks. Verify that late writes or retries cannot overwrite a newer representation with stale copied values.
4. Remove the old contract only after actual consumer and data-readiness evidence supports it. Rehearse rollback within each phase, acknowledging that discarded information may not be reconstructable. Unavailable consumer evidence blocks contraction, not preparation or additive testing.

## Acceptance
- Mixed-version fixtures preserve required reads/writes throughout the declared compatibility window.
- Contraction requires observed consumer/backfill readiness and a phase-specific recovery boundary.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
