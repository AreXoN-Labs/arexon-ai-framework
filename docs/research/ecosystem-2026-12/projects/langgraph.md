# langgraph: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://docs.langchain.com/oss/python/langgraph/overview](https://docs.langchain.com/oss/python/langgraph/overview). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph/tree/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db): `288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db`, branch `main`, observed `2026-12-13T08:32:36.301592+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T00:37:50Z`. GitHub latest-release metadata: `1.3.3`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **13** of **714** enumerated blob paths. README evidence: `E-langgraph-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python graph library compiles StateGraph into a Pregel execution model with state schemas, reducers, nodes and edges. Checkpoint savers and stores are separable packages. This is an orchestration substrate rather than a ready-made coding host.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Interrupts enable application approval boundaries; serializing and replaying state introduces data and side-effect trust boundaries. Graph execution alone does not confine arbitrary node code.

## Context, memory and agents

Graph state and channels make context explicit; callers decide what belongs in model messages. A general context-compression algorithm is not inferred from checkpointing.

BaseCheckpointSaver, InMemorySaver and checkpoint migration tests are visible. InMemorySaver explicitly stores in RAM; durable claims require a persistent adapter. A separate conformance package describes adapter validation.

StateGraph/Pregel can express branching, subgraphs and agent workflows. Human interruption and replay require application handling and idempotent external tools.

## Installation, updates, requirements and dependencies

Core manifest requires Python >=3.11. Checkpoint backends are separate dependencies; managed deployment is optional and is not included in the MIT library guarantee.

langchain-core, checkpoint and prebuilt packages plus optional database backends; pinned package versions and lockfiles need later integration review.

## Testing and verification

Selected test source files: **2**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`libs/langgraph/tests/test_checkpoint_migration.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/tests/test_checkpoint_migration.py#L1) — `E-langgraph-010`, test source; NOT_RUN.
- [`libs/langgraph/tests/test_pregel.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/tests/test_pregel.py#L1) — `E-langgraph-011`, test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/.github/workflows/ci.yml#L1) — `E-langgraph-013`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-022 | I | [`libs/langgraph/langgraph/graph/state.py:135`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/langgraph/graph/state.py#L135) | State graph nodes/edges/reducers compile to execution. |
| CAP-024 | I | [`libs/checkpoint/langgraph/checkpoint/base/__init__.py:207`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/checkpoint/langgraph/checkpoint/base/__init__.py#L207) | Checkpoint saver contract exists; durability varies by backend. |
| CAP-020 | I | [`libs/langgraph/langgraph/types.py:969`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/langgraph/types.py#L969) | Interrupt contract enables application approval/resume. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root and core manifest observed. Hosted platform terms and backend dependencies are separate.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No database migration, replay, serialization exploit, distributed throughput or process-crash test was run. Large runtime/test files were sampled at graph/checkpoint boundaries.

Consider a small durable state contract, adapter conformance suite and explicit interrupt/resume semantics; reject memory-only checkpoints as durable recovery evidence.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/LICENSE#L1) — `E-langgraph-001`; license/notice declaration.
- [`README.md`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/README.md#L1) — `E-langgraph-002`; documentation/procedure.
- [`libs/langgraph/pyproject.toml`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/pyproject.toml#L1) — `E-langgraph-003`; manifest/build configuration.
- [`libs/langgraph/langgraph/graph/state.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/langgraph/graph/state.py#L1) — `E-langgraph-004`; implementation.
- [`libs/langgraph/langgraph/pregel/_loop.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/langgraph/pregel/_loop.py#L1) — `E-langgraph-005`; implementation.
- [`libs/langgraph/langgraph/pregel/main.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/langgraph/pregel/main.py#L1) — `E-langgraph-006`; implementation.
- [`libs/checkpoint/langgraph/checkpoint/base/__init__.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/checkpoint/langgraph/checkpoint/base/__init__.py#L1) — `E-langgraph-007`; implementation.
- [`libs/checkpoint/langgraph/checkpoint/memory/__init__.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/checkpoint/langgraph/checkpoint/memory/__init__.py#L1) — `E-langgraph-008`; implementation.
- [`libs/langgraph/langgraph/types.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/langgraph/types.py#L1) — `E-langgraph-009`; implementation.
- [`libs/langgraph/tests/test_checkpoint_migration.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/tests/test_checkpoint_migration.py#L1) — `E-langgraph-010`; test source; NOT_RUN.
- [`libs/langgraph/tests/test_pregel.py`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/langgraph/tests/test_pregel.py#L1) — `E-langgraph-011`; test source; NOT_RUN.
- [`libs/checkpoint-conformance/README.md`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/libs/checkpoint-conformance/README.md#L1) — `E-langgraph-012`; documentation/procedure.
- [`.github/workflows/ci.yml`](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/.github/workflows/ci.yml#L1) — `E-langgraph-013`; CI configuration; NOT_RUN upstream.
