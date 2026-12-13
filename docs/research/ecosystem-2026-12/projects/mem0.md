# mem0: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://docs.mem0.ai/](https://docs.mem0.ai/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [mem0ai/mem0](https://github.com/mem0ai/mem0/tree/50d6f4435b39a94fcc410fc25b45e237849d3bc5): `50d6f4435b39a94fcc410fc25b45e237849d3bc5`, branch `main`, observed `2026-12-13T08:32:38.765814+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T12:50:25Z`. GitHub latest-release metadata: `ts-v3.3.1`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **11** of **1843** enumerated blob paths. README evidence: `E-mem0-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python memory library plus server/auth and multiple SDK/integration surfaces. Library, self-hosted server and managed platform are distinct delivery modes.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Memory methods validate identities and search inputs; server auth includes password/API-key handling. Cross-user leakage and secret rotation were not tested.

## Context, memory and agents

Retrieval returns selected stored memories rather than preserving an entire transcript; relevance and injection resilience are unqualified.

Memory add/search/update/delete paths and configuration exist. Retention/decay/export features must be checked per OSS versus managed mode.

Memory service integrates with hosts; it is not a full agent orchestration runtime.

## Installation, updates, requirements and dependencies

Python >=3.10,<4.0; pip/npm library, Docker self-host and managed service are documented. None installed.

LLM for extraction, embeddings/vector stores and optional graph/NLP/server services.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/memory/test_decay_feature_notice.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/tests/memory/test_decay_feature_notice.py#L1) — `E-mem0-006`, test source; NOT_RUN.
- [`tests/memory/test_decay_usage_notice.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/tests/memory/test_decay_usage_notice.py#L1) — `E-mem0-007`, test source; NOT_RUN.
- [`tests/memory/test_json_prompt_fix.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/tests/memory/test_json_prompt_fix.py#L1) — `E-mem0-008`, test source; NOT_RUN.
- [`.github/workflows/ci-gate.yml`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/.github/workflows/ci-gate.yml#L1) — `E-mem0-011`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-026 | I | [`mem0/memory/main.py:487`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/mem0/memory/main.py#L487) | Memory extraction/storage/search API and identity validation. |
| CAP-046 | I | [`server/auth.py:47`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/server/auth.py#L47) | Server credential verification implementation. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root observed; provider, storage, NLP and managed-service obligations remain separate.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

README explicitly attributes some benchmark numbers to proprietary managed-platform optimizations; they do not prove OSS performance.

Consider entity-scoped memory CRUD with deletion/export provenance; benchmark contamination, precision and token cost.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/LICENSE#L1) — `E-mem0-001`; license/notice declaration.
- [`README.md`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/README.md#L1) — `E-mem0-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/pyproject.toml#L1) — `E-mem0-003`; manifest/build configuration.
- [`mem0/memory/main.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/mem0/memory/main.py#L1) — `E-mem0-004`; implementation.
- [`mem0/configs/base.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/mem0/configs/base.py#L1) — `E-mem0-005`; implementation.
- [`tests/memory/test_decay_feature_notice.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/tests/memory/test_decay_feature_notice.py#L1) — `E-mem0-006`; test source; NOT_RUN.
- [`tests/memory/test_decay_usage_notice.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/tests/memory/test_decay_usage_notice.py#L1) — `E-mem0-007`; test source; NOT_RUN.
- [`tests/memory/test_json_prompt_fix.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/tests/memory/test_json_prompt_fix.py#L1) — `E-mem0-008`; test source; NOT_RUN.
- [`server/auth.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/server/auth.py#L1) — `E-mem0-009`; implementation.
- [`server/routers/auth.py`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/server/routers/auth.py#L1) — `E-mem0-010`; implementation.
- [`.github/workflows/ci-gate.yml`](https://github.com/mem0ai/mem0/blob/50d6f4435b39a94fcc410fc25b45e237849d3bc5/.github/workflows/ci-gate.yml#L1) — `E-mem0-011`; CI configuration; NOT_RUN upstream.
