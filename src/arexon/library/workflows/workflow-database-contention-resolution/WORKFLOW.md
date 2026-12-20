---
name: workflow-database-contention-resolution
description: "Resolve a concrete database contention mechanism while preserving transaction correctness."
license: MIT
---

# Database Contention Resolution

## Activation

Use when blocking or deadlocks affect a bounded database workload. Exclude killing live sessions or weakening isolation as a shortcut.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Capture transaction boundaries, lock observations, provider version, and a representative failure trace. Separate lock waiting from query execution time before selecting a remedy.

2. Reproduce the relevant interleaving in an authorized test environment. Compare transaction shortening, lock ordering, indexing, and isolation choices against required consistency.

3. Implement the smallest justified assigned change and rerun the original interleaving plus a competing transaction case. Check rollback and connection cleanup after failure.

4. Request independent consistency and concurrency review. If the proposed remedy trades correctness for throughput, surface the decision instead of presenting it as an unconditional improvement.

5. Return bounded performance observations, correctness evidence, and operational prerequisites. Preserve live intervention, provider variants, and production workload claims as separately gated scope.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- The remedy addresses an evidenced contention mechanism and preserves required consistency.

- Failure cleanup and competing transactions have reviewed, exact-scope evidence.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
