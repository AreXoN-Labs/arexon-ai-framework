# llamaindex: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://docs.llamaindex.ai/](https://docs.llamaindex.ai/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [run-llama/llama_index](https://github.com/run-llama/llama_index/tree/abf5e30743f8c2c46fce69c9a935091e10423fb9): `abf5e30743f8c2c46fce69c9a935091e10423fb9`, branch `main`, observed `2026-12-13T08:32:44.075726+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T12:27:39Z`. GitHub latest-release metadata: `v0.14.26`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **7** of **9753** enumerated blob paths. README evidence: `E-llamaindex-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python RAG ecosystem separates core vector indexes, memory blocks and evaluators from many optional integrations.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Document ingestion and connectors may expose data to providers; retrieval/LLM judging do not establish trusted facts.

## Context, memory and agents

VectorStoreIndex creates retrievers; FaithfulnessEvaluator asks a model to judge grounding. Evaluation quality depends on model/prompt/data.

Memory module supports blocks and chat-store interfaces; database durability and isolation were not qualified.

Agent integrations exist in broader tree; this assessment targets knowledge/memory/evaluation rather than complete orchestration.

## Installation, updates, requirements and dependencies

Python >=3.11,<4.0 core; integration packages are separate. No embeddings or index built.

Vector/embedding providers, SQL/chat storage and optional connector packages.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-009 | I | [`llama-index-core/llama_index/core/indices/vector_store/base.py:36`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/llama_index/core/indices/vector_store/base.py#L36) | Vector retrieval index implementation. |
| CAP-026 | I | [`llama-index-core/llama_index/core/memory/memory.py:103`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/llama_index/core/memory/memory.py#L103) | Memory-block contract; durability depends on storage. |
| CAP-049 | I | [`llama-index-core/llama_index/core/evaluation/faithfulness.py:98`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/llama_index/core/evaluation/faithfulness.py#L98) | Model-based grounding evaluator, not factual proof. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root/core observed; data, provider models and each integration require item-level review.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Monorepo breadth is not fully audited. No evidence that every connector has equivalent licensing, security or benchmark quality.

Consider explicit retrieval/memory/evaluator interfaces and evidence-bearing document chunks.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/LICENSE#L1) — `E-llamaindex-001`; license/notice declaration.
- [`README.md`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/README.md#L1) — `E-llamaindex-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/pyproject.toml#L1) — `E-llamaindex-003`; manifest/build configuration.
- [`llama-index-core/pyproject.toml`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/pyproject.toml#L1) — `E-llamaindex-004`; manifest/build configuration.
- [`llama-index-core/llama_index/core/memory/memory.py`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/llama_index/core/memory/memory.py#L1) — `E-llamaindex-005`; implementation.
- [`llama-index-core/llama_index/core/indices/vector_store/base.py`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/llama_index/core/indices/vector_store/base.py#L1) — `E-llamaindex-006`; implementation.
- [`llama-index-core/llama_index/core/evaluation/faithfulness.py`](https://github.com/run-llama/llama_index/blob/abf5e30743f8c2c46fce69c9a935091e10423fb9/llama-index-core/llama_index/core/evaluation/faithfulness.py#L1) — `E-llamaindex-007`; implementation.
