# deepagents: project assessment

Overall qualification: **PARTIAL**. Tier **C**. Supplemental source screening; no full implementation audit.

Official documentation entry: [https://docs.langchain.com/oss/python/deepagents/overview](https://docs.langchain.com/oss/python/deepagents/overview). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents/tree/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7): `dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7`, branch `main`, observed `2026-12-13T08:32:45.544499+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T08:18:20Z`. GitHub latest-release metadata: `deepagents==0.7.49`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **10** of **2006** enumerated blob paths. README evidence: `E-deepagents-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python graph factory composes filesystem, subagent, memory and summarization middleware on LangGraph/LangChain; supplemental screening.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Memory module explicitly warns that filesystem backend can read/write the entire filesystem and recommends isolation or approval. Virtual filesystem APIs are not proof of confinement.

## Context, memory and agents

Graph imports summarization middleware; selected memory/subagent middleware controls prompt content and delegation context.

Memory middleware loads stored knowledge; inherited checkpointer/backend choice determines persistence.

create_deep_agent graph factory combines subagents and human-in-loop middleware.

## Installation, updates, requirements and dependencies

Python >=3.11,<4.0 package; optional execution backends. No graph executed.

LangGraph, LangChain, model providers and filesystem/sandbox adapters.

## Testing and verification

Selected test source files: **2**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`libs/deepagents/tests/unit_tests/middleware/test_memory_middleware.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/tests/unit_tests/middleware/test_memory_middleware.py#L1) — `E-deepagents-008`, test source; NOT_RUN.
- [`libs/deepagents/tests/unit_tests/middleware/test_memory_middleware_async.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/tests/unit_tests/middleware/test_memory_middleware_async.py#L1) — `E-deepagents-009`, test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/.github/workflows/ci.yml#L1) — `E-deepagents-010`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-023 | I | [`libs/deepagents/deepagents/middleware/subagents.py:1`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/deepagents/middleware/subagents.py#L1) | Subagent middleware; screening only. |
| CAP-028 | I | [`libs/deepagents/deepagents/graph.py:63`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/deepagents/graph.py#L63) | Graph composes summarization middleware; screening only. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root/package observed; inherited backend and provider licenses separate.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Tier C screening; broader CLI/code harness and production backend qualification remain outside scope.

Consider middleware composition while preventing unreviewed host-filesystem authority and inherited memory trust.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/LICENSE#L1) — `E-deepagents-001`; license/notice declaration.
- [`README.md`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/README.md#L1) — `E-deepagents-002`; documentation/procedure.
- [`libs/deepagents/pyproject.toml`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/pyproject.toml#L1) — `E-deepagents-003`; manifest/build configuration.
- [`libs/deepagents/deepagents/graph.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/deepagents/graph.py#L1) — `E-deepagents-004`; implementation.
- [`libs/deepagents/deepagents/middleware/filesystem.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/deepagents/middleware/filesystem.py#L1) — `E-deepagents-005`; implementation.
- [`libs/deepagents/deepagents/middleware/memory.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/deepagents/middleware/memory.py#L1) — `E-deepagents-006`; implementation.
- [`libs/deepagents/deepagents/middleware/subagents.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/deepagents/middleware/subagents.py#L1) — `E-deepagents-007`; implementation.
- [`libs/deepagents/tests/unit_tests/middleware/test_memory_middleware.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/tests/unit_tests/middleware/test_memory_middleware.py#L1) — `E-deepagents-008`; test source; NOT_RUN.
- [`libs/deepagents/tests/unit_tests/middleware/test_memory_middleware_async.py`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/libs/deepagents/tests/unit_tests/middleware/test_memory_middleware_async.py#L1) — `E-deepagents-009`; test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/langchain-ai/deepagents/blob/dead1ca5e2e62fdbf7a09a0e966f2768dea78dc7/.github/workflows/ci.yml#L1) — `E-deepagents-010`; CI configuration; NOT_RUN upstream.
