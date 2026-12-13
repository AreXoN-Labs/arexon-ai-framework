# continue: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://docs.continue.dev/](https://docs.continue.dev/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [continuedev/continue](https://github.com/continuedev/continue/tree/5522c6f44ca0ac3528b37244818fbfa39b5af470): `5522c6f44ca0ac3528b37244818fbfa39b5af470`, branch `main`, observed `2026-12-13T08:32:37.422278+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-09T10:05:43Z`. GitHub latest-release metadata: `v2.0.0-vscode`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **10** of **3058** enumerated blob paths. README evidence: `E-continue-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

TypeScript coding-assistant clients share context providers, codebase indexing and model integrations.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

MCP connection handles authentication/error states; local provider access remains host-authority. No sandbox qualification.

## Context, memory and agents

CodebaseContextProvider and snippet indexes select repository context; retrieval quality is NOT_RUN.

Indexes provide project knowledge retrieval; durable agent memory/replay is not established by this slice.

IDE/CLI integration rather than a general workflow orchestration library.

## Installation, updates, requirements and dependencies

README states read-only/no longer actively maintained and a final 2.0.0 release; API archived=false is recorded separately.

IDE hosts, indexing storage, model APIs and optional Ollama/MCP endpoints.

## Testing and verification

Selected test source files: **2**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`core/indexing/CodeSnippetsIndex.test.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/indexing/CodeSnippetsIndex.test.ts#L1) — `E-continue-006`, test source; NOT_RUN.
- [`core/indexing/CodebaseIndexer.test.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/indexing/CodebaseIndexer.test.ts#L1) — `E-continue-008`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-009 | I | [`core/context/providers/CodebaseContextProvider.ts:9`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/context/providers/CodebaseContextProvider.ts#L9) | Codebase retrieval provider; maintenance ceased by README. |
| CAP-004 | I | [`core/llm/llms/Ollama.ts:152`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/llm/llms/Ollama.ts#L152) | Local-provider client adapter, not local inference engine itself. |
| CAP-015 | I | [`core/context/mcp/MCPConnection.ts:63`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/context/mcp/MCPConnection.ts#L63) | MCP connection lifecycle. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root observed; service and model terms remain separate.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Documentary maintenance cessation matters even though GitHub archived flag is false. No current client execution.

Consider pluggable context providers and local-model adapters as historical design references.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/LICENSE#L1) — `E-continue-001`; license/notice declaration.
- [`README.md`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/README.md#L1) — `E-continue-002`; documentation/procedure.
- [`package.json`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/package.json#L1) — `E-continue-003`; manifest/build configuration.
- [`core/context/providers/CodebaseContextProvider.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/context/providers/CodebaseContextProvider.ts#L1) — `E-continue-004`; implementation.
- [`core/context/mcp/MCPConnection.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/context/mcp/MCPConnection.ts#L1) — `E-continue-005`; implementation.
- [`core/indexing/CodeSnippetsIndex.test.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/indexing/CodeSnippetsIndex.test.ts#L1) — `E-continue-006`; test source; NOT_RUN.
- [`core/indexing/CodeSnippetsIndex.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/indexing/CodeSnippetsIndex.ts#L1) — `E-continue-007`; implementation.
- [`core/indexing/CodebaseIndexer.test.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/indexing/CodebaseIndexer.test.ts#L1) — `E-continue-008`; test source; NOT_RUN.
- [`core/llm/llms/Ollama.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/llm/llms/Ollama.ts#L1) — `E-continue-009`; implementation.
- [`core/context/mcp/MCPConnection.vitest.ts`](https://github.com/continuedev/continue/blob/5522c6f44ca0ac3528b37244818fbfa39b5af470/core/context/mcp/MCPConnection.vitest.ts#L1) — `E-continue-010`; implementation.
