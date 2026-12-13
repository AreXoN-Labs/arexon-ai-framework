# cline: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://docs.cline.bot/](https://docs.cline.bot/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [cline/cline](https://github.com/cline/cline/tree/e75f316da78292d15add2865b89eec8503f24b55): `e75f316da78292d15add2865b89eec8503f24b55`, branch `main`, observed `2026-12-13T08:32:34.888745+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T13:11:32Z`. GitHub latest-release metadata: `v4.1.28`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **14** of **4560** enumerated blob paths. README evidence: `E-cline-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

TypeScript/Bun monorepo now centers a shared SDK core with CLI, VS Code and desktop clients. The selected SDK includes runtime safety, MCP extensions, session transactions and team orchestration. Root README explicitly says JetBrains plugins are not open-sourced.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Interactive approval controller, disabled-MCP-tool policies and runtime sandbox exports are separate surfaces. Rules in runtime/safety/rules.ts format instructions, so that file alone is not enforcement. Checkpoint restore first captures a worktree transaction.

## Context, memory and agents

Compaction preparation computes target budgets and transforms tool-result/history projections. Tests include preservation of tool pairs; these are source observations, not measured token savings.

Session checkpoint restoration and team recovery records exist. A shadow/worktree restore is different from restoring external side effects or a database transaction.

AgentTeam manages member configuration, task results and interrupted-run recovery. SDK plugins and MCP clients extend tool execution; external tools retain host permissions unless separately isolated.

## Installation, updates, requirements and dependencies

CLI npm installation, desktop downloads and IDE distribution are documented; SDK package version 0.2.2 differs from product release metadata. Manifest engines are registered separately.

Shared core, llms and client packages; Git, model endpoints, MCP transports and optional desktop runtime. License and availability of every separately shipped plugin are not established.

## Testing and verification

Selected test source files: **2**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`sdk/packages/core/src/runtime/safety/rules.test.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/runtime/safety/rules.test.ts#L1) — `E-cline-013`, test source; NOT_RUN.
- [`sdk/packages/core/src/extensions/context/compaction.test.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/context/compaction.test.ts#L1) — `E-cline-014`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-002 | D | [`README.md:74`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/README.md#L74) | IDE workflow is documented; current IDE client not launched. |
| CAP-003 | D | [`README.md:60`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/README.md#L60) | Native desktop management is documented. |
| CAP-006 | D | [`README.md:177`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/README.md#L177) | Public SDK example exposes a JSON-schema tool contract. |
| CAP-010 | I | [`sdk/packages/core/src/runtime/safety/rules.ts:49`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/runtime/safety/rules.ts#L49) | Rules are formatted/loaded into the system prompt; enforcement is a separate concern. |
| CAP-015 | I | [`sdk/packages/core/src/extensions/mcp/client.ts:213`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/mcp/client.ts#L213) | Stdio and URL MCP clients implement transport handling. |
| CAP-020 | I | [`apps/cli/src/runtime/interactive/approvals.ts:39`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/apps/cli/src/runtime/interactive/approvals.ts#L39) | Interactive tool approval controller exists. |
| CAP-023 | I | [`sdk/packages/core/src/extensions/tools/team/multi-agent.ts:239`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/tools/team/multi-agent.ts#L239) | Team runtime coordinates task ownership/results/recovery. |
| CAP-024 | I | [`sdk/packages/core/src/session/checkpoint-restore.ts:50`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/session/checkpoint-restore.ts#L50) | Worktree capture precedes destructive checkpoint restore. |
| CAP-028 | I | [`sdk/packages/core/src/extensions/context/compaction.ts:268`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/context/compaction.ts#L268) | Context preparation/compaction strategy exists. |
| CAP-037 | D | [`README.md:167`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/README.md#L167) | SDK plugin extension is documented. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root and selected SDK Apache-2.0. Open core source does not establish redistribution rights for closed plugins or vendor services.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Large compaction/team source units were reviewed by selected symbols and call sections. Full SDK, scheduler, connector, sandbox and JetBrains semantics remain outside this slice; no client platform was launched.

Consider a single reusable engine with auditable approval adapters, recovery records and transactional file restoration. Require the same policy behavior across graphical and headless clients.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/LICENSE#L1) — `E-cline-001`; license/notice declaration.
- [`README.md`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/README.md#L1) — `E-cline-002`; documentation/procedure.
- [`package.json`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/package.json#L1) — `E-cline-003`; manifest/build configuration.
- [`sdk/packages/core/package.json`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/package.json#L1) — `E-cline-004`; manifest/build configuration.
- [`sdk/packages/core/src/runtime/safety/rules.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/runtime/safety/rules.ts#L1) — `E-cline-005`; implementation.
- [`sdk/packages/core/src/session/checkpoint-restore.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/session/checkpoint-restore.ts#L1) — `E-cline-006`; implementation.
- [`sdk/packages/core/src/extensions/context/compaction.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/context/compaction.ts#L1) — `E-cline-007`; implementation.
- [`sdk/packages/core/src/extensions/mcp/client.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/mcp/client.ts#L1) — `E-cline-008`; implementation.
- [`sdk/packages/core/src/extensions/mcp/policies.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/mcp/policies.ts#L1) — `E-cline-009`; implementation.
- [`sdk/packages/core/src/extensions/tools/team/multi-agent.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/tools/team/multi-agent.ts#L1) — `E-cline-010`; implementation.
- [`sdk/packages/core/src/runtime/index.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/runtime/index.ts#L1) — `E-cline-011`; implementation.
- [`apps/cli/src/runtime/interactive/approvals.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/apps/cli/src/runtime/interactive/approvals.ts#L1) — `E-cline-012`; implementation.
- [`sdk/packages/core/src/runtime/safety/rules.test.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/runtime/safety/rules.test.ts#L1) — `E-cline-013`; test source; NOT_RUN.
- [`sdk/packages/core/src/extensions/context/compaction.test.ts`](https://github.com/cline/cline/blob/e75f316da78292d15add2865b89eec8503f24b55/sdk/packages/core/src/extensions/context/compaction.test.ts#L1) — `E-cline-014`; test source; NOT_RUN.
