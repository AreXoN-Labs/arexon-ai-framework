# microsoft-agent-framework: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://learn.microsoft.com/en-us/agent-framework/](https://learn.microsoft.com/en-us/agent-framework/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [microsoft/agent-framework](https://github.com/microsoft/agent-framework/tree/b9385bb774ec1d3a19d736606c38618cc4c75f21): `b9385bb774ec1d3a19d736606c38618cc4c75f21`, branch `main`, observed `2026-12-13T08:32:36.236417+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T08:21:35Z`. GitHub latest-release metadata: `python-1.27.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **17** of **5786** enumerated blob paths. README evidence: `E-microsoft-agent-framework-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python/.NET framework with provider adapters, sessions, middleware and graph workflows; README points to a separate Go repository, which is not audited here. Python WorkflowBuilder and checkpoint state expose typed execution boundaries.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

MiddlewareFailure documents fail-closed behavior and warns about side effects in threads that cannot be interrupted. Tool/MCP approval and middleware ordering need end-to-end review; provider integration does not confer authority.

## Context, memory and agents

SessionContext and ContextProvider collect messages, instructions, tools and middleware by source. Context persistence and prompt composition are separate from filesystem instruction discovery.

WorkflowCheckpoint records topology signatures, previous checkpoint IDs and executor state. Runner creates checkpoints at superstep boundaries; durability depends on storage implementation and serialization compatibility.

Agents, workflow edges and fan-out compose specialist execution. Migration claims in AutoGen/Semantic Kernel README are vendor documentation, not a demonstrated compatibility result.

## Installation, updates, requirements and dependencies

Python package installation and .NET packages are documented. Python core manifest defines the selected requirements. Optional laboratory and cloud hosting packages have separate prerequisites.

Core Python/.NET packages, chosen provider SDKs, MCP and storage adapters. Go is documented but source coverage is NOT_RUN.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`python/packages/core/tests/core/test_middleware.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/tests/core/test_middleware.py#L1) — `E-microsoft-agent-framework-010`, test source; NOT_RUN.
- [`python/packages/core/tests/core/test_middleware_context_result.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/tests/core/test_middleware_context_result.py#L1) — `E-microsoft-agent-framework-011`, test source; NOT_RUN.
- [`python/packages/core/tests/core/test_middleware_future.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/tests/core/test_middleware_future.py#L1) — `E-microsoft-agent-framework-012`, test source; NOT_RUN.
- [`.github/workflows/python-test-coverage.yml`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/.github/workflows/python-test-coverage.yml#L1) — `E-microsoft-agent-framework-016`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-022 | I | [`python/packages/core/agent_framework/_workflows/_workflow_builder.py:48`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_workflows/_workflow_builder.py#L48) | Typed workflow builder composes executors and edges. |
| CAP-024 | I | [`python/packages/core/agent_framework/_workflows/_checkpoint.py:565`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_workflows/_checkpoint.py#L565) | Concrete file checkpoint storage exists; crash guarantees not executed. |
| CAP-025 | I | [`python/packages/core/agent_framework/_sessions.py:996`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_sessions.py#L996) | Session history provider extension contract exists. |
| CAP-040 | I | [`python/packages/core/agent_framework/_middleware.py:98`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_middleware.py#L98) | Middleware failure/abort semantics are explicit; threads may retain side effects. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root MIT observed. Third-party systems and hosted services retain separate terms explicitly acknowledged by the README.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No migration, cloud credential, distributed runtime, .NET or Go execution was qualified. Workflow topology checks do not prove external side-effect exactly-once semantics.

Consider source-keyed context providers, topology-aware checkpoints and middleware with explicit termination/failure semantics; test cancellation and duplicate side effects.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/LICENSE#L1) — `E-microsoft-agent-framework-001`; license/notice declaration.
- [`README.md`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/README.md#L1) — `E-microsoft-agent-framework-002`; documentation/procedure.
- [`python/packages/core/pyproject.toml`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/pyproject.toml#L1) — `E-microsoft-agent-framework-003`; manifest/build configuration.
- [`python/packages/core/agent_framework/_agents.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_agents.py#L1) — `E-microsoft-agent-framework-004`; implementation.
- [`python/packages/core/agent_framework/_mcp.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_mcp.py#L1) — `E-microsoft-agent-framework-005`; implementation.
- [`python/packages/core/agent_framework/_middleware.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_middleware.py#L1) — `E-microsoft-agent-framework-006`; implementation.
- [`python/packages/core/agent_framework/_workflows/_checkpoint.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_workflows/_checkpoint.py#L1) — `E-microsoft-agent-framework-007`; implementation.
- [`python/packages/core/agent_framework/_workflows/_runner.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_workflows/_runner.py#L1) — `E-microsoft-agent-framework-008`; implementation.
- [`python/packages/core/agent_framework/_workflows/_workflow_builder.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_workflows/_workflow_builder.py#L1) — `E-microsoft-agent-framework-009`; implementation.
- [`python/packages/core/tests/core/test_middleware.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/tests/core/test_middleware.py#L1) — `E-microsoft-agent-framework-010`; test source; NOT_RUN.
- [`python/packages/core/tests/core/test_middleware_context_result.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/tests/core/test_middleware_context_result.py#L1) — `E-microsoft-agent-framework-011`; test source; NOT_RUN.
- [`python/packages/core/tests/core/test_middleware_future.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/tests/core/test_middleware_future.py#L1) — `E-microsoft-agent-framework-012`; test source; NOT_RUN.
- [`docs/decisions/0001-agent-run-response.md`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/docs/decisions/0001-agent-run-response.md#L1) — `E-microsoft-agent-framework-013`; documentation/procedure.
- [`docs/decisions/0002-agent-tools.md`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/docs/decisions/0002-agent-tools.md#L1) — `E-microsoft-agent-framework-014`; documentation/procedure.
- [`docs/decisions/0003-agent-opentelemetry-instrumentation.md`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/docs/decisions/0003-agent-opentelemetry-instrumentation.md#L1) — `E-microsoft-agent-framework-015`; documentation/procedure.
- [`.github/workflows/python-test-coverage.yml`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/.github/workflows/python-test-coverage.yml#L1) — `E-microsoft-agent-framework-016`; CI configuration; NOT_RUN upstream.
- [`python/packages/core/agent_framework/_sessions.py`](https://github.com/microsoft/agent-framework/blob/b9385bb774ec1d3a19d736606c38618cc4c75f21/python/packages/core/agent_framework/_sessions.py#L1) — `E-microsoft-agent-framework-017`; implementation.
