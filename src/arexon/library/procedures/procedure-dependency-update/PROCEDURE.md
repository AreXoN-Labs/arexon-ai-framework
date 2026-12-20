---
name: procedure-dependency-update
description: "Update a dependency with bounded compatibility evidence. Use for a requested version change of an existing component."
license: MIT
---

# Update a dependency with bounded compatibility evidence

## Activation

Use for a requested version change of an existing component. Do not upgrade unrelated packages, install new tools or rebuild a stable runtime as a side effect. Blueprint only; current authority still applies.

## Procedure

1. Pin the current component, target version and reason for the change. Inspect existing provenance and compatibility evidence before selecting an artifact or invoking the established dependency tool.

2. Review authoritative release and license changes for the exact target when available. Identify affected APIs, transitive payload changes and any new redistribution obligation relevant to the actual product.

3. Apply only the authorized dependency change through the existing mechanism. Keep manifest, lock and packaged-content differences attributable rather than accepting an unexplained broad resolver refresh.

4. Run tests at the affected public boundary and inspect the resulting distribution when its contents changed. Preserve failures and distinguish source compatibility from actual installed behavior.

5. Hand off exact old/new identities, evidence and rollback conditions for independent review. An unresolved provenance or platform question blocks only its dependent qualification scope.

## Acceptance

- Dependency and transitive changes are explicit and correspond to the intended update.
- Affected behavior and rights are checked without hiding unresolved provenance or qualifying unexecuted platforms.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
