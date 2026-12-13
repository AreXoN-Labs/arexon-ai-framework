# qmd: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://github.com/tobi/qmd](https://github.com/tobi/qmd). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [tobi/qmd](https://github.com/tobi/qmd/tree/335195b753096a232a6a0171ec9c1e11f0d51719): `335195b753096a232a6a0171ec9c1e11f0d51719`, branch `main`, observed `2026-12-13T08:32:43.306422+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-05T15:37:12Z`. GitHub latest-release metadata: `v2.9.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **12** of **329** enumerated blob paths. README evidence: `E-qmd-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

TypeScript local document search/index with lexical/vector/reranking model support and MCP server.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Project-config trust uses approvals; MCP origin guard constrains HTTP origins/hosts. Retrieved content still must remain untrusted data.

## Context, memory and agents

Store query/index APIs and local LLM interfaces retrieve relevant project documents instead of injecting entire corpora.

Local document index is project knowledge; deletion/reindex semantics and persistence durability remain unqualified.

MCP search tool consumed by hosts; not a general agent orchestration engine.

## Installation, updates, requirements and dependencies

Node package manifest and local model/native bindings; first-use model acquisition was not run.

Local database, embeddings/reranker and node-llama-cpp; weights/hardware requirements vary.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`test/_helpers/store-init-worker.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/test/_helpers/store-init-worker.ts#L1) — `E-qmd-006`, test source; NOT_RUN.
- [`test/eval-deep-research.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/test/eval-deep-research.ts#L1) — `E-qmd-007`, test source; NOT_RUN.
- [`test/metadata-search.test.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/test/metadata-search.test.ts#L1) — `E-qmd-008`, test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/.github/workflows/ci.yml#L1) — `E-qmd-012`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-009 | I | [`src/store.ts:118`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/store.ts#L118) | Document search/index store implementation. |
| CAP-016 | I | [`src/mcp/server.ts:16`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/mcp/server.ts#L16) | MCP search server implementation. |
| CAP-044 | I | [`src/trust.ts:28`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/trust.ts#L28) | Content/config trust lifecycle; retrieved data still untrusted. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root observed; model weights and native dependencies need independent checks.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No corpus relevance, index corruption, origin bypass or latency benchmark executed. Local inference cost still includes hardware/resources.

Consider local-first hybrid knowledge retrieval with hash-scoped trust for executable project configuration.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/LICENSE#L1) — `E-qmd-001`; license/notice declaration.
- [`README.md`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/README.md#L1) — `E-qmd-002`; documentation/procedure.
- [`package.json`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/package.json#L1) — `E-qmd-003`; manifest/build configuration.
- [`src/llm.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/llm.ts#L1) — `E-qmd-004`; implementation.
- [`src/store.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/store.ts#L1) — `E-qmd-005`; implementation.
- [`test/_helpers/store-init-worker.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/test/_helpers/store-init-worker.ts#L1) — `E-qmd-006`; test source; NOT_RUN.
- [`test/eval-deep-research.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/test/eval-deep-research.ts#L1) — `E-qmd-007`; test source; NOT_RUN.
- [`test/metadata-search.test.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/test/metadata-search.test.ts#L1) — `E-qmd-008`; test source; NOT_RUN.
- [`src/mcp/server.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/mcp/server.ts#L1) — `E-qmd-009`; implementation.
- [`src/mcp/origin-guard.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/mcp/origin-guard.ts#L1) — `E-qmd-010`; implementation.
- [`src/trust.ts`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/src/trust.ts#L1) — `E-qmd-011`; implementation.
- [`.github/workflows/ci.yml`](https://github.com/tobi/qmd/blob/335195b753096a232a6a0171ec9c1e11f0d51719/.github/workflows/ci.yml#L1) — `E-qmd-012`; CI configuration; NOT_RUN upstream.
