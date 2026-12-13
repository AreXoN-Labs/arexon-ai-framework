# copilot: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://github.com/microsoft/copilot-sdk/tree/main/docs](https://github.com/microsoft/copilot-sdk/tree/main/docs). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [microsoft/copilot-sdk](https://github.com/microsoft/copilot-sdk/tree/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe): `7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe`, branch `main`, observed `2026-12-13T08:32:40.474359+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T05:19:36Z`. GitHub latest-release metadata: `v2.0.12`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **7** of **5901** enumerated blob paths. README evidence: `E-copilot-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Multi-language SDK now drives a native Rust runtime over protocol-4 JSON-RPC, default in-process via C ABI, with spawned or standalone alternatives. The source does not describe the old Node CLI architecture as current.

Primary language metadata: Rust. This is not an exhaustive language census.

## Security and permissions

In-process runtime document explicitly says it is not a sandbox and runtime panic can terminate host application. SDK permission callbacks need careful policy; approve-all examples are not safe defaults.

## Context, memory and agents

Session/client APIs carry configuration and transcript state; actual runtime context selection remains outside this SDK source slice.

Resume/transcript APIs are visible; native runtime persistence and crash consistency are unqualified.

Client/session abstractions expose tools, hooks and permissions across languages, with documented schema-portability differences.

## Installation, updates, requirements and dependencies

Language-specific packages bundle/download/provide runtime artifacts differently. Node snapshot version 0.0.0-dev is not the GitHub release version.

Native runtime artifacts, JSON-RPC/C ABI, provider/subscription or BYOK setup; language-specific build tools.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-020 | I | [`nodejs/src/session.ts:66`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/nodejs/src/session.ts#L66) | SDK carries permission callback types; native enforcement unqualified. |
| CAP-025 | I | [`nodejs/src/client.ts:1062`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/nodejs/src/client.ts#L1062) | Client session-resume API exists; native backend persistence not qualified. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

SDK root MIT; shipped native runtime and service/model terms require separate verification before redistribution/integration.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Public SDK MIT does not establish open-source native engine rights or zero-cost service access. Runtime source/license chain and all language parity remain PARTIAL.

Consider transport-independent client contracts and explicit crash-isolation choices; keep proprietary backend optional.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/LICENSE#L1) — `E-copilot-001`; license/notice declaration.
- [`README.md`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/README.md#L1) — `E-copilot-002`; documentation/procedure.
- [`nodejs/package.json`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/nodejs/package.json#L1) — `E-copilot-003`; manifest/build configuration.
- [`nodejs/src/client.ts`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/nodejs/src/client.ts#L1) — `E-copilot-004`; implementation.
- [`nodejs/src/session.ts`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/nodejs/src/session.ts#L1) — `E-copilot-005`; implementation.
- [`docs/setup/in-process-runtime.md`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/docs/setup/in-process-runtime.md#L1) — `E-copilot-006`; documentation/procedure.
- [`docs/getting-started.md`](https://github.com/microsoft/copilot-sdk/blob/7c74ceaef6dfd3fcd8936f03d24540c6aeef7cfe/docs/getting-started.md#L1) — `E-copilot-007`; documentation/procedure.
