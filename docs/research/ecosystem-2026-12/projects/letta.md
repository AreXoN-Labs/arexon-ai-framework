# letta: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://docs.letta.com/](https://docs.letta.com/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [letta-ai/letta](https://github.com/letta-ai/letta/tree/8816d3a8516893bfdc0fa14bfb1235226012e295): `8816d3a8516893bfdc0fa14bfb1235226012e295`, branch `main`, observed `2026-12-13T08:32:38.705983+00:00`. Archived flag: `False`; last pushed metadata: `2026-10-18T22:28:04Z`. GitHub latest-release metadata: `0.16.8`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **4** of **12** enumerated blob paths. README evidence: `E-letta-002`.
- [letta-ai/letta-code](https://github.com/letta-ai/letta-code/tree/1c67902208f17ddf23f78106b936e353a30b6a85): `1c67902208f17ddf23f78106b936e353a30b6a85`, branch `main`, observed `2026-12-13T08:37:30.475893+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T07:49:52Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **12** of **2485** enumerated blob paths. README evidence: `E-letta-runtime-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Canonical repository now redirects readers to Letta Code, separately pinned here as the current TypeScript harness/App Server source. Historical Python API server is on archive branch, not the audited current implementation.

Primary language metadata: not classified, TypeScript. This is not an exhaustive language census.

## Security and permissions

Letta Code permission checker and workspace sandbox guard distinguish policy and execution scope; memory paths and credential boundaries need adversarial tests.

## Context, memory and agents

Agent-scoped memory filesystem and settings feed context; context retention and model behavior are NOT_RUN.

Memory filesystem and Git-backed memory commits/sync implement persistence mechanisms. Local MemFS code must be distinguished from Letta Cloud identity/synchronization defaults.

Current harness exposes agent settings and runtime integration; old MemGPT/server architecture is not attributed to this HEAD.

## Installation, updates, requirements and dependencies

Canonical README points to npm Letta Code and App Server; companion manifest version 0.34.99 and requirements are recorded separately.

Node/TypeScript harness, Git, model/backend APIs and optional cloud services.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`src/agent/memory-filesystem.test.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/memory-filesystem.test.ts#L1) — `E-letta-runtime-011`, test source; NOT_RUN.
- [`.github/workflows/ci-main-extended.yml`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/.github/workflows/ci-main-extended.yml#L1) — `E-letta-runtime-012`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-027 | I | [`src/agent/memory-git.ts:46`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/memory-git.ts#L46) | Versioned memory writes and synchronization interfaces. |
| CAP-026 | I | [`src/agent/memory-filesystem.ts:40`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/memory-filesystem.ts#L40) | Agent-scoped knowledge filesystem, distinct from transcript. |
| CAP-019 | I | [`src/permissions/checker.ts:8`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/permissions/checker.ts#L8) | Permission checks exist; all call sites not audited. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Both sampled roots Apache-2.0; cloud accounts and model contracts are separate.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No local/Cloud account, server, sync conflict, repair or memory poisoning test was run. Historical V1 releases do not version this companion.

Consider inspectable versioned memory and scoped memory roots; qualify export/delete, synchronization and conflict handling independently.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/letta-ai/letta/blob/8816d3a8516893bfdc0fa14bfb1235226012e295/LICENSE#L1) — `E-letta-001`; license/notice declaration.
- [`README.md`](https://github.com/letta-ai/letta/blob/8816d3a8516893bfdc0fa14bfb1235226012e295/README.md#L1) — `E-letta-002`; documentation/procedure.
- [`SECURITY.md`](https://github.com/letta-ai/letta/blob/8816d3a8516893bfdc0fa14bfb1235226012e295/SECURITY.md#L1) — `E-letta-003`; documentation/procedure.
- [`PRIVACY.md`](https://github.com/letta-ai/letta/blob/8816d3a8516893bfdc0fa14bfb1235226012e295/PRIVACY.md#L1) — `E-letta-004`; documentation/procedure.
- [`package.json`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/package.json#L1) — `E-letta-runtime-001`; manifest/build configuration.
- [`README.md`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/README.md#L1) — `E-letta-runtime-002`; documentation/procedure.
- [`LICENSE`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/LICENSE#L1) — `E-letta-runtime-003`; license/notice declaration.
- [`src/agent-presets.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent-presets.ts#L1) — `E-letta-runtime-004`; implementation.
- [`src/agent-settings.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent-settings.ts#L1) — `E-letta-runtime-005`; implementation.
- [`src/agent/acting-user.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/acting-user.ts#L1) — `E-letta-runtime-006`; implementation.
- [`src/agent/memory-filesystem.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/memory-filesystem.ts#L1) — `E-letta-runtime-007`; implementation.
- [`src/agent/memory-git.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/memory-git.ts#L1) — `E-letta-runtime-008`; implementation.
- [`src/permissions/checker.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/permissions/checker.ts#L1) — `E-letta-runtime-009`; implementation.
- [`src/permissions/workspace-sandbox.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/permissions/workspace-sandbox.ts#L1) — `E-letta-runtime-010`; implementation.
- [`src/agent/memory-filesystem.test.ts`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/src/agent/memory-filesystem.test.ts#L1) — `E-letta-runtime-011`; test source; NOT_RUN.
- [`.github/workflows/ci-main-extended.yml`](https://github.com/letta-ai/letta-code/blob/1c67902208f17ddf23f78106b936e353a30b6a85/.github/workflows/ci-main-extended.yml#L1) — `E-letta-runtime-012`; CI configuration; NOT_RUN upstream.
