# crewai: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://docs.crewai.com/](https://docs.crewai.com/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI/tree/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150): `a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150`, branch `main`, observed `2026-12-13T08:32:37.508968+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T07:39:15Z`. GitHub latest-release metadata: `1.15.52`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **12** of **54651** enumerated blob paths. README evidence: `E-crewai-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python monorepo separates Agents, Crews and Flow runtime/persistence; a commercial control-plane suite is also advertised.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Tools and code execution require application policy; telemetry and external integrations need explicit opt-out/data review.

## Context, memory and agents

Agent/Crew state and flow state shape context; prompt effectiveness and context-window behavior are untested.

FlowPersistence defines save/load/history contracts; a contract alone is not a crash-durable storage qualification.

Crew coordinates agent tasks; Flow composes execution and persistence. Managed AMP features are not inferred to be OSS core.

## Installation, updates, requirements and dependencies

Python >=3.10,<3.14; UV-based CLI scaffolding, installation and upgrade are documented but unexecuted.

Python workspace, LLM/provider adapters, flow persistence and optional tools/services.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`lib/crewai/tests/memory/test_encoding_flow_analyze_fallback.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/tests/memory/test_encoding_flow_analyze_fallback.py#L1) — `E-crewai-009`, test source; NOT_RUN.
- [`lib/crewai/tests/telemetry/test_flow_crew_span_integration.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/tests/telemetry/test_flow_crew_span_integration.py#L1) — `E-crewai-010`, test source; NOT_RUN.
- [`lib/crewai/tests/telemetry/test_flow_telemetry.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/tests/telemetry/test_flow_telemetry.py#L1) — `E-crewai-011`, test source; NOT_RUN.
- [`.github/workflows/tests.yml`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/.github/workflows/tests.yml#L1) — `E-crewai-012`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-022 | I | [`lib/crewai/src/crewai/flow/flow.py:37`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/flow/flow.py#L37) | Flow facade delegates execution to RuntimeFlow; deeper runtime not audited. |
| CAP-023 | I | [`lib/crewai/src/crewai/crew.py:156`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/crew.py#L156) | Crew composes agent tasks. |
| CAP-024 | I | [`lib/crewai/src/crewai/flow/persistence/base.py:38`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/flow/persistence/base.py#L38) | Flow persistence save/load contract; backend guarantees untested. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root observed. Commercial platform services and every tool dependency require separate rights review.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Large source tree and thin Flow facade require following runtime packages before deeper claims; runtime execution and enterprise parity are NOT_RUN.

Consider typed event workflows separated from role/task collaboration and backend storage contracts.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/LICENSE#L1) — `E-crewai-001`; license/notice declaration.
- [`README.md`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/README.md#L1) — `E-crewai-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/pyproject.toml#L1) — `E-crewai-003`; manifest/build configuration.
- [`lib/crewai/pyproject.toml`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/pyproject.toml#L1) — `E-crewai-004`; manifest/build configuration.
- [`lib/crewai/src/crewai/agent/core.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/agent/core.py#L1) — `E-crewai-005`; implementation.
- [`lib/crewai/src/crewai/crew.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/crew.py#L1) — `E-crewai-006`; implementation.
- [`lib/crewai/src/crewai/flow/flow.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/flow/flow.py#L1) — `E-crewai-007`; implementation.
- [`lib/crewai/src/crewai/flow/persistence/base.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/src/crewai/flow/persistence/base.py#L1) — `E-crewai-008`; implementation.
- [`lib/crewai/tests/memory/test_encoding_flow_analyze_fallback.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/tests/memory/test_encoding_flow_analyze_fallback.py#L1) — `E-crewai-009`; test source; NOT_RUN.
- [`lib/crewai/tests/telemetry/test_flow_crew_span_integration.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/tests/telemetry/test_flow_crew_span_integration.py#L1) — `E-crewai-010`; test source; NOT_RUN.
- [`lib/crewai/tests/telemetry/test_flow_telemetry.py`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/lib/crewai/tests/telemetry/test_flow_telemetry.py#L1) — `E-crewai-011`; test source; NOT_RUN.
- [`.github/workflows/tests.yml`](https://github.com/crewAIInc/crewAI/blob/a3bed5bab0c9905644b5e0bd63b1ab06cf0bb150/.github/workflows/tests.yml#L1) — `E-crewai-012`; CI configuration; NOT_RUN upstream.
