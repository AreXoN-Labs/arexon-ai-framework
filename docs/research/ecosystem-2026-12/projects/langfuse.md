# langfuse: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://langfuse.com/docs](https://langfuse.com/docs). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [langfuse/langfuse](https://github.com/langfuse/langfuse/tree/370bd76bf28d92c9b7140832dc3c3f97a812aa39): `370bd76bf28d92c9b7140832dc3c3f97a812aa39`, branch `main`, observed `2026-12-13T08:32:43.372318+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T06:09:02Z`. GitHub latest-release metadata: `v4.98.0`. It does not version this HEAD snapshot. API license classification: `NOASSERTION` (non-authoritative; see licensing below). Selected files: **15** of **9496** enumerated blob paths. README evidence: `E-langfuse-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Open-core TypeScript observability/evaluation platform with web UI, shared packages and server-side cost calculation; tree also contains a Rust gateway.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Trace content can expose prompts, outputs, keys or personal data. RBAC paths and commercial boundaries need separate review; self-hosting alone does not ensure redaction.

## Context, memory and agents

Traces/prompts/skill versions provide engineering records, not enforcement of a coding agent instruction hierarchy.

Trace datasets and observations are audit data; not automatically semantic agent memory.

Observes agents and providers rather than replacing their runtime.

## Installation, updates, requirements and dependencies

Self-hosting and cloud are documented; database/queue/storage requirements and resource sizing were not executed.

Node/web services, databases, queue/storage, model prices and optional commercial features.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`web/src/features/filters/config/tracingSearchRegistry.clienttest.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/filters/config/tracingSearchRegistry.clienttest.ts#L1) — `E-langfuse-011`, test source; NOT_RUN.
- [`.github/workflows/ci-runtime-analyst.lock.yml`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/.github/workflows/ci-runtime-analyst.lock.yml#L1) — `E-langfuse-014`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-031 | I | [`packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts:143`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L143) | Price/usage-driven cost calculation; not guaranteed billing equivalence. |
| CAP-032 | D | [`README.md:77`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/README.md#L77) | Observability/tracing documented; server ingestion path not reviewed. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root MIT explicitly excludes ee/, web/src/ee/, worker/src/ee/ and packages/shared/src/server/ee/; ee/LICENSE is commercial. No EE copying proposed.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Cost calculations depend on usage/pricing inputs; not a hard spend cap. No production scalability, tracing overhead or data deletion test.

Consider OpenTelemetry export and a local evidence/cost UI with redaction, retention and portable export.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/LICENSE#L1) — `E-langfuse-001`; license/notice declaration.
- [`README.md`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/README.md#L1) — `E-langfuse-002`; documentation/procedure.
- [`package.json`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/package.json#L1) — `E-langfuse-003`; manifest/build configuration.
- [`ee/LICENSE`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/ee/LICENSE#L1) — `E-langfuse-004`; license/notice declaration.
- [`web/src/features/rbac/server/allInvitesRoutes.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/rbac/server/allInvitesRoutes.ts#L1) — `E-langfuse-005`; implementation.
- [`web/src/features/rbac/server/allMembersRoutes.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/rbac/server/allMembersRoutes.ts#L1) — `E-langfuse-006`; implementation.
- [`web/src/features/rbac/server/evictUserAccessCaches.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/rbac/server/evictUserAccessCaches.ts#L1) — `E-langfuse-007`; implementation.
- [`packages/shared/src/server/topics/cost-estimate.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/packages/shared/src/server/topics/cost-estimate.ts#L1) — `E-langfuse-008`; implementation.
- [`packages/shared/src/server/topics/costs.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/packages/shared/src/server/topics/costs.ts#L1) — `E-langfuse-009`; implementation.
- [`web/src/features/datasets/lib/costCalculations.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/datasets/lib/costCalculations.ts#L1) — `E-langfuse-010`; implementation.
- [`web/src/features/filters/config/tracingSearchRegistry.clienttest.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/filters/config/tracingSearchRegistry.clienttest.ts#L1) — `E-langfuse-011`; test source; NOT_RUN.
- [`web/src/features/filters/config/tracingSearchRegistry.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/web/src/features/filters/config/tracingSearchRegistry.ts#L1) — `E-langfuse-012`; implementation.
- [`packages/shared/package.json`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/packages/shared/package.json#L1) — `E-langfuse-013`; manifest/build configuration.
- [`.github/workflows/ci-runtime-analyst.lock.yml`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/.github/workflows/ci-runtime-analyst.lock.yml#L1) — `E-langfuse-014`; CI configuration; NOT_RUN upstream.
- [`packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts`](https://github.com/langfuse/langfuse/blob/370bd76bf28d92c9b7140832dc3c3f97a812aa39/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L1) — `E-langfuse-015`; implementation.
