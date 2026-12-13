# opencode: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://opencode.ai/docs](https://opencode.ai/docs). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [anomalyco/opencode](https://github.com/anomalyco/opencode/tree/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5): `e63e5a4b3f7fc50141c86d60fd38583e6d7026c5`, branch `dev`, observed `2026-12-13T08:32:34.826238+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T08:31:02Z`. GitHub latest-release metadata: `v2.5.1`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **16** of **16753** enumerated blob paths. README evidence: `E-opencode-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

TypeScript monorepo separates core services, CLI, server, protocol/schema, plugins and application UI; the tree also contains Rust clients and AI libraries. Effect services express permission and session operations. This is a coding harness and host, not a workflow-skills package alone.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Permission assertions use rule effects and explicit blocked/declined/corrected outcomes; missing agent permissions default to a deny rule. MCP connections introduce external processes and remote credentials. Application permission checks are distinct from an OS sandbox.

## Context, memory and agents

SessionCompaction.Service manages estimates, triggers and background summaries. Configuration discovery has platform-specific hosts. Summary fidelity and instruction retention have not been tested here.

Session operations, search indexing and persisted permission records are visible; no cross-device or crash-consistency guarantee is qualified.

README describes build, plan and general agents. Agent policy and plugin interfaces allow different tool access; multi-agent safety is not established by these declarations.

## Installation, updates, requirements and dependencies

README lists npm, Homebrew, Linux package managers, Nix and desktop artifacts for macOS/Windows/Linux. The install script is unexecuted; automatic latest channels are mutable.

Core TypeScript/Effect and package workspace; provider APIs and MCP servers are separately trusted dependencies. CLI and root manifests identify 2.5.1 at this snapshot.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`packages/core/test/lib/permission.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/test/lib/permission.ts#L1) — `E-opencode-013`, test source; NOT_RUN.
- [`packages/core/test/permission.test.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/test/permission.test.ts#L1) — `E-opencode-014`, test source; NOT_RUN.
- [`packages/core/test/plugin/permission-assert.test.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/test/plugin/permission-assert.test.ts#L1) — `E-opencode-015`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-001 | D | [`README.md:46`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/README.md#L46) | Terminal coding host and package installation are documented. |
| CAP-003 | D | [`README.md:65`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/README.md#L65) | Desktop application is documented; platform execution unqualified. |
| CAP-015 | I | [`packages/core/src/mcp/index.ts:75`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/mcp/index.ts#L75) | MCP client types and service operations exist. |
| CAP-019 | I | [`packages/core/src/permission.ts:29`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/permission.ts#L29) | Missing agent rules default to deny and assertions are explicit. |
| CAP-028 | I | [`packages/core/src/session/compaction.ts:82`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/session/compaction.ts#L82) | Session compaction service manages context transitions. |
| CAP-038 | D | [`README.md:71`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/README.md#L71) | macOS/Windows/Linux desktop distributions are documented. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root MIT observed. Embedded dependencies and redistributed desktop artifacts need their own component review.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

The dev branch snapshot is not a claim that every file belongs to the latest stable release. Native Rust and UI parity, full policy call-chain coverage, installers and all transitive licenses remain unqualified.

Consider a policy service shared by CLI and UI, typed protocol contracts and compaction lifecycle events; require independent instruction-retention and permission-bypass tests.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/LICENSE#L1) — `E-opencode-001`; license/notice declaration.
- [`README.md`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/README.md#L1) — `E-opencode-002`; documentation/procedure.
- [`package.json`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/package.json#L1) — `E-opencode-003`; manifest/build configuration.
- [`packages/core/src/permission.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/permission.ts#L1) — `E-opencode-004`; implementation.
- [`packages/core/src/session/compaction.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/session/compaction.ts#L1) — `E-opencode-005`; implementation.
- [`packages/core/src/session/runner/index.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/session/runner/index.ts#L1) — `E-opencode-006`; implementation.
- [`packages/core/src/session/search-index.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/session/search-index.ts#L1) — `E-opencode-007`; implementation.
- [`packages/core/src/session/session.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/session/session.ts#L1) — `E-opencode-008`; implementation.
- [`packages/core/src/config/discovery.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/config/discovery.ts#L1) — `E-opencode-009`; implementation.
- [`packages/core/src/config/host.bun.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/config/host.bun.ts#L1) — `E-opencode-010`; implementation.
- [`packages/core/src/config/host.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/config/host.ts#L1) — `E-opencode-011`; implementation.
- [`packages/core/src/mcp/index.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/src/mcp/index.ts#L1) — `E-opencode-012`; implementation.
- [`packages/core/test/lib/permission.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/test/lib/permission.ts#L1) — `E-opencode-013`; test source; NOT_RUN.
- [`packages/core/test/permission.test.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/test/permission.test.ts#L1) — `E-opencode-014`; test source; NOT_RUN.
- [`packages/core/test/plugin/permission-assert.test.ts`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/core/test/plugin/permission-assert.test.ts#L1) — `E-opencode-015`; test source; NOT_RUN.
- [`packages/cli/package.json`](https://github.com/anomalyco/opencode/blob/e63e5a4b3f7fc50141c86d60fd38583e6d7026c5/packages/cli/package.json#L1) — `E-opencode-016`; manifest/build configuration.
