# autogen: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://microsoft.github.io/autogen/](https://microsoft.github.io/autogen/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [microsoft/autogen](https://github.com/microsoft/autogen/tree/8390985108cb1e3881f5f7297765758d8ad2540c): `8390985108cb1e3881f5f7297765758d8ad2540c`, branch `main`, observed `2026-12-13T08:32:37.861468+00:00`. Archived flag: `True`; last pushed metadata: `2026-11-12T10:19:36Z`. GitHub latest-release metadata: `python-v0.7.5`. It does not version this HEAD snapshot. API license classification: `CC-BY-4.0` (non-authoritative; see licensing below). Selected files: **8** of **1837** enumerated blob paths. README evidence: `E-autogen-003`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Layered Python/.NET system: event-driven Core, higher-level AgentChat, extension providers/executors and Studio/Bench tooling.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Docker executor is explicit external execution infrastructure; README warns to trust MCP servers and says archived code receives no security fixes.

## Context, memory and agents

Model-context and message-runtime abstractions are visible; no compression/retention guarantees are qualified.

ListMemory stores a list and supports context insertion; it is not automatically persistent semantic memory.

SingleThreadedAgentRuntime implements message delivery and lifecycle; higher-level orchestration is a separate layer.

## Installation, updates, requirements and dependencies

Python >=3.10 core; README/API both indicate archive and migration direction to Microsoft Agent Framework.

Core, AgentChat, extensions, provider clients and optional Docker daemon.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`python/packages/autogen-core/tests/test_runtime.py`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-core/tests/test_runtime.py#L1) — `E-autogen-008`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-023 | I | [`python/packages/autogen-core/src/autogen_core/_single_threaded_agent_runtime.py:149`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-core/src/autogen_core/_single_threaded_agent_runtime.py#L149) | Event-driven agent runtime in archived code. |
| CAP-021 | I | [`python/packages/autogen-ext/src/autogen_ext/code_executors/docker/_docker_code_executor.py:68`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-ext/src/autogen_ext/code_executors/docker/_docker_code_executor.py#L68) | Container executor uses external Docker authority; isolation not independently tested. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

LICENSE-CODE is MIT while repository/documentation LICENSE is CC-BY-4.0; API license badge alone would misclassify code.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Archived reference; no safe production suitability or migration equivalence inferred. Studio is documented as prototype-oriented.

Consider layered message runtime and extension contracts; prefer maintained successors for new integrations.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/LICENSE#L1) — `E-autogen-001`; license/notice declaration.
- [`LICENSE-CODE`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/LICENSE-CODE#L1) — `E-autogen-002`; license/notice declaration.
- [`README.md`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/README.md#L1) — `E-autogen-003`; documentation/procedure.
- [`python/packages/autogen-core/pyproject.toml`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-core/pyproject.toml#L1) — `E-autogen-004`; manifest/build configuration.
- [`python/packages/autogen-core/src/autogen_core/_single_threaded_agent_runtime.py`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-core/src/autogen_core/_single_threaded_agent_runtime.py#L1) — `E-autogen-005`; implementation.
- [`python/packages/autogen-core/src/autogen_core/memory/_list_memory.py`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-core/src/autogen_core/memory/_list_memory.py#L1) — `E-autogen-006`; implementation.
- [`python/packages/autogen-ext/src/autogen_ext/code_executors/docker/_docker_code_executor.py`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-ext/src/autogen_ext/code_executors/docker/_docker_code_executor.py#L1) — `E-autogen-007`; implementation.
- [`python/packages/autogen-core/tests/test_runtime.py`](https://github.com/microsoft/autogen/blob/8390985108cb1e3881f5f7297765758d8ad2540c/python/packages/autogen-core/tests/test_runtime.py#L1) — `E-autogen-008`; test source; NOT_RUN.
