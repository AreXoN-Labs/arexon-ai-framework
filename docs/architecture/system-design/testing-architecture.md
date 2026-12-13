# Testing architecture and design validation

This stage delivers design documents and original **architecture-data validation**,
not production runtime tests. The proposed product acceptance cases are NOT_RUN.
See [verification guide](verification.md) for actual structural checks and evidence.

## Future test layers

- Domain unit/property cases: typed envelopes, hierarchy, digest identity, state
  transitions, dependency conflicts, budget/counter semantics and invalid data.
- Contract cases per port/adapter: malformed/partial/out-of-order frames, unknown
  versions, explicit unsupported operations, denied grants and unknown native state.
- Integration cases: source→context→evidence→gate on synthetic research/doc/data/
  software tasks, package metadata and read-only diagnostics without real providers.
- Security cases: instruction injection, forged grant/receipt, cross-project data,
  path/symlink/reparse/archive races, revoked trust, secrets/egress and critical hooks.
- Persistence cases: crash/fault at each artifact/rename/fsync/SQLite boundary,
  concurrent CLI writers, stale ownership fences, deleted sources and schema drift.
- Native platform/client cases: clean install/use/uninstall/rollback, exact config
  and instruction behavior, confinement, cancellation, usage and artifact rights.
- Resource/UX cases: cold/warm startup, RSS, bounded parser/queue memory, contention,
  accessible diagnostics and optional UI injection; measure before setting support claims.

Use deterministic offline doubles by default; tests must fail if they accidentally
invoke a model, real network/tool action or credential. Fixtures are original or
separately licensed and use disposable isolated roots and synthetic canaries.
Shared interface conformance cases do not establish native OS semantics. Unit tests,
source-test presence, current foundation CI and benchmark results have different
qualification scope and must never be merged into one PASS count.

[88 acceptance-plan rows](acceptance-test-plan.csv) retain each behavior's specific
positive criterion and boundary-negative requirement; the excluded branding row is
a non-inclusion/attribution check, not an implemented feature. Before production,
Stage 05 must expand generic malformed/stale/denied cases into exact deterministic
fixtures, expected outputs, crash points and platform-specific acceptance. This
architecture does not pretend those fixture implementations already exist.

## Current design-data checks

The original validator reconstructs all frozen public inputs from Git, compares
complete record identities, verifies every UCF/innovation/family/edge allocation,
retained statuses, 17-contract dependency order, valid ports/ADRs and declared import
DAG. Negative mutations must demonstrate rejection of omissions, wrong sources,
invalid references/cycles and false runtime/status promotion. Such checks prove
bounded structural consistency; independent review is still required for semantic
soundness, feasible implementation and trust-boundary coverage. No design test
asserts a production sandbox, durability, token saving or compatibility result.
