# phoenix: project assessment

Overall qualification: **PARTIAL**. Tier **C**. Supplemental source screening; no full implementation audit.

Official documentation entry: [https://arize.com/docs/phoenix](https://arize.com/docs/phoenix). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix/tree/94df9a4395ef242616b0bf78dd04dee6cfb806af): `94df9a4395ef242616b0bf78dd04dee6cfb806af`, branch `main`, observed `2026-12-13T08:32:45.941482+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T12:10:22Z`. GitHub latest-release metadata: `arize-phoenix-evals-v5.0.0`. It does not version this HEAD snapshot. API license classification: `NOASSERTION` (non-authoritative; see licensing below). Selected files: **10** of **10603** enumerated blob paths. README evidence: `E-phoenix-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python/TypeScript observability and evaluation platform with traces, datasets and API permission helpers; supplemental screening.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

CanAccessAgentSession checks session access; trace payloads and evaluation inputs require privacy/retention policy. API helper alone is not full authorization review.

## Context, memory and agents

Trace attributes and evaluators expose run context for analysis, not host instruction enforcement.

Dataset/trace records are evidence storage; not necessarily runtime agent memory.

Observes/evaluates external agents; agent-related APIs do not imply a general orchestration host.

## Installation, updates, requirements and dependencies

Python >=3.11,<3.16 manifest; no server or evaluator launched.

Web/API/telemetry dependencies, storage and optional model-based evaluators.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-046 | I | [`src/phoenix/server/api/agent_helpers.py:16`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/server/api/agent_helpers.py#L16) | API session permission helper; screening only. |
| CAP-033 | I | [`packages/phoenix-evals/src/phoenix/evals/evaluators.py:175`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/packages/phoenix-evals/src/phoenix/evals/evaluators.py#L175) | Evaluator abstractions; separate package license scope still needs review. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Elastic-2.0 root/manifest observed, including hosted-service restrictions. Component license may differ; no blanket MIT redistribution proposal.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Tier C screening and source-available license restrictions; root README open-source wording does not override actual ELv2 terms.

Consider standard trace schemas and evaluator interfaces conceptually, without assuming MIT-compatible code reuse.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/LICENSE#L1) — `E-phoenix-001`; license/notice declaration.
- [`README.md`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/README.md#L1) — `E-phoenix-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/pyproject.toml#L1) — `E-phoenix-003`; manifest/build configuration.
- [`src/phoenix/server/api/__init__.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/server/api/__init__.py) — `E-phoenix-004`; implementation.
- [`src/phoenix/server/api/agent_helpers.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/server/api/agent_helpers.py#L1) — `E-phoenix-005`; implementation.
- [`src/phoenix/server/api/annotation_metrics.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/server/api/annotation_metrics.py#L1) — `E-phoenix-006`; implementation.
- [`packages/phoenix-evals/src/phoenix/evals/evaluators.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/packages/phoenix-evals/src/phoenix/evals/evaluators.py#L1) — `E-phoenix-007`; implementation.
- [`src/phoenix/trace/__init__.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/trace/__init__.py#L1) — `E-phoenix-008`; implementation.
- [`src/phoenix/trace/attributes.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/trace/attributes.py#L1) — `E-phoenix-009`; implementation.
- [`src/phoenix/trace/dsl/__init__.py`](https://github.com/Arize-ai/phoenix/blob/94df9a4395ef242616b0bf78dd04dee6cfb806af/src/phoenix/trace/dsl/__init__.py#L1) — `E-phoenix-010`; implementation.
