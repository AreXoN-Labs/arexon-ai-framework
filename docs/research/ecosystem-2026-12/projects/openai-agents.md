# openai-agents: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://openai.github.io/openai-agents-python/](https://openai.github.io/openai-agents-python/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [openai/openai-agents-python](https://github.com/openai/openai-agents-python/tree/f997fdc44f9a99b6c41d5b75ea59620100144c58): `f997fdc44f9a99b6c41d5b75ea59620100144c58`, branch `main`, observed `2026-12-13T08:32:36.227293+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T06:21:18Z`. GitHub latest-release metadata: `v0.27.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **15** of **1738** enumerated blob paths. README evidence: `E-openai-agents-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python SDK separates Agent configuration, run loop, function tools, handoffs, guardrails, session stores, MCP and tracing exporters. It is a library, not the Codex product/runtime.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Input/output guardrails return tripwire results; approval-gated tools suspend runs and resume with serialized state. Guardrails and approval callbacks require application policy and are not OS confinement.

## Context, memory and agents

HandoffInputData can filter transferred history. Run state and session history are distinct; history persistence alone is not complete workflow checkpointing.

SQLiteSession implements storage and file locking; documentation describes resuming approval-interrupted runs with the same session/storage. Broader memory adapters are visible in the tree but not qualified here.

Handoff and Agent.as_tool support specialist delegation. Nested approvals are documented as run-wide; behavior was inspected in source/docs, not executed.

## Installation, updates, requirements and dependencies

Python >=3.10; pip/uv and optional voice/Redis/sandbox extras. No provider request, sandbox dependency or package install was performed.

OpenAI client, Pydantic, tracing and MCP libraries plus optional provider/session/sandbox packages. OpenAI-compatible SDK usage does not imply free inference.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/test_guardrails.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/tests/test_guardrails.py#L1) — `E-openai-agents-011`, test source; NOT_RUN.
- [`.github/workflows/tests.yml`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/.github/workflows/tests.yml#L1) — `E-openai-agents-015`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-006 | I | [`src/agents/agent.py:136`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/agent.py#L136) | Agent tool configuration is typed. |
| CAP-020 | D | [`docs/human_in_the_loop.md:7`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/docs/human_in_the_loop.md#L7) | Tool approval and interrupted-run resumption are documented. |
| CAP-023 | I | [`src/agents/handoffs/__init__.py:72`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/handoffs/__init__.py#L72) | Specialist handoff abstraction exists. |
| CAP-025 | I | [`src/agents/memory/sqlite_session.py:18`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/memory/sqlite_session.py#L18) | SQLite-backed conversation history exists. |
| CAP-032 | I | [`src/agents/tracing/processors.py:45`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/tracing/processors.py#L45) | Trace exporter lifecycle exists; payload privacy remains application policy. |
| CAP-048 | I | [`src/agents/handoffs/__init__.py:72`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/handoffs/__init__.py#L72) | Handoff input data can be transformed/filtered. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root observed. SDK license does not license OpenAI service access, hosted tools or model outputs from every provider.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No live model, handoff, replay, encryption or sandbox test. Exported traces can contain sensitive tool and model data; tracing configuration/redaction needs explicit product policy.

Consider a compact Agent/Runner abstraction, handoff input filters, approval state serialization and replaceable tracing exporters.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/LICENSE#L1) — `E-openai-agents-001`; license/notice declaration.
- [`README.md`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/README.md#L1) — `E-openai-agents-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/pyproject.toml#L1) — `E-openai-agents-003`; manifest/build configuration.
- [`src/agents/agent.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/agent.py#L1) — `E-openai-agents-004`; implementation.
- [`src/agents/guardrail.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/guardrail.py#L1) — `E-openai-agents-005`; implementation.
- [`src/agents/run.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/run.py#L1) — `E-openai-agents-006`; implementation.
- [`src/agents/handoffs/__init__.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/handoffs/__init__.py#L1) — `E-openai-agents-007`; implementation.
- [`src/agents/memory/sqlite_session.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/memory/sqlite_session.py#L1) — `E-openai-agents-008`; implementation.
- [`src/agents/mcp/server.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/mcp/server.py#L1) — `E-openai-agents-009`; implementation.
- [`src/agents/tracing/processors.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/src/agents/tracing/processors.py#L1) — `E-openai-agents-010`; implementation.
- [`tests/test_guardrails.py`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/tests/test_guardrails.py#L1) — `E-openai-agents-011`; test source; NOT_RUN.
- [`docs/human_in_the_loop.md`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/docs/human_in_the_loop.md#L1) — `E-openai-agents-012`; documentation/procedure.
- [`docs/sessions/index.md`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/docs/sessions/index.md#L1) — `E-openai-agents-013`; documentation/procedure.
- [`docs/tracing.md`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/docs/tracing.md#L1) — `E-openai-agents-014`; documentation/procedure.
- [`.github/workflows/tests.yml`](https://github.com/openai/openai-agents-python/blob/f997fdc44f9a99b6c41d5b75ea59620100144c58/.github/workflows/tests.yml#L1) — `E-openai-agents-015`; CI configuration; NOT_RUN upstream.
