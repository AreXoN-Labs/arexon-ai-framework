---
name: procedure-db-change
description: "Execute a reversible application database change. Use for an authorized schema or data migration in an already supported database environment."
license: MIT
---

# Execute a reversible application database change

## Activation

Use for an authorized schema or data migration in an already supported database environment. Do not treat a migration script or in-memory test as full production recovery qualification. Blueprint only; current authority still applies.

## Procedure

1. Identify the engine, exact current schema and application callers affected. State the target invariant and whether rollback is genuinely reversible after new writes occur.

2. Prepare the existing project backup and recovery path before the authorized mutation. Verify the backup scope and input identity instead of assuming a copied file is consistent.

3. Run the smallest migration through the supported transaction or staged mechanism. Keep progress and partial-effect status observable where the engine cannot make every step atomic.

4. Exercise old/new application access, constraints and failure injection in the permitted test environment. Check restore into a fresh destination when recovery is part of the acceptance.

5. Hand off the new schema identity, validation results and irreversible limits. Do not replay a failed migration without inspecting its actual current completion state.

## Acceptance

- Target constraints and supported application reads/writes work on the migrated test state.
- Failure and recovery evidence preserve data and distinguish reversible steps from irreversible changes.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
