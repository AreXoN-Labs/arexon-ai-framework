# pydantic-ai: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://pydantic.dev/docs/ai/](https://pydantic.dev/docs/ai/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai/tree/a710693104df41d7b9ba1459b243667735b9641b): `a710693104df41d7b9ba1459b243667735b9641b`, branch `main`, observed `2026-12-13T08:32:36.153052+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T04:16:42Z`. GitHub latest-release metadata: `v2.81.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **18** of **7854** enumerated blob paths. README evidence: `E-pydantic-ai-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Typed Python Agent API builds on an internal agent graph, tool schemas and provider adapters. Durable-execution integrations are separate capabilities. The snapshot includes a wider coding harness, which was not exhaustively audited.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Tool schemas validate input shape; deferred approval and usage limits control selected operations. These mechanisms do not sanitize arbitrary tool implementations or supply OS isolation by themselves.

## Context, memory and agents

Agent graph manages model messages and run context; UsageLimits checks request/token/cost boundaries. Test sources cover carried usage and delegated-child limits; no measured spend enforcement is claimed.

Durable-execution base and conversation/run identifiers expose recovery integration hooks. Engine-specific persistence, retries and external side effects remain unexecuted.

Agents and typed dependencies support tool-based composition. Integrations with external workflow engines are implementation modules, not evidence that every engine is interchangeable.

## Installation, updates, requirements and dependencies

Python >=3.11 manifests; optional slim/provider/durable packages and a broader harness. Documentation provides TestModel and a global block on unintended model requests for offline testing.

Pydantic, graph/model/provider libraries, genai-prices and optional workflow/sandbox providers. Transitive packages and model licenses are not fully assessed.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/test_usage_limits.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/tests/test_usage_limits.py#L1) — `E-pydantic-ai-011`, test source; NOT_RUN.
- [`.github/workflows/ci-duration-report.yml`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/.github/workflows/ci-duration-report.yml#L1) — `E-pydantic-ai-014`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-006 | I | [`pydantic_ai_slim/pydantic_ai/tools.py:434`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/tools.py#L434) | Typed tool metadata/schema handling exists. |
| CAP-030 | I | [`pydantic_ai_slim/pydantic_ai/usage.py:552`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/usage.py#L552) | Checks explicit request/token/usage limits. |
| CAP-036 | D | [`docs/testing.md:21`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/docs/testing.md#L21) | Offline model-test guidance blocks accidental real requests. |
| CAP-039 | I | [`pydantic_ai_slim/pydantic_ai/agent/__init__.py:969`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/agent/__init__.py#L969) | Agent API accepts typed output contracts. |
| CAP-047 | I | [`pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py:142`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py#L142) | Concrete Temporal agent integration exists; engine not executed. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root and slim package MIT observed; external workflow engines, model weights and provider contracts require separate review.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Selected core and usage tests were inspected; output validation, approval replay, all engines and native sandboxes remain NOT_RUN. Version is a moving development snapshot, not inferred from a live documentation site.

Consider typed tool boundaries, explicit offline model fakes and hierarchical usage accounting. Benchmark budget checks before requests and after provider-reported usage separately.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/LICENSE#L1) — `E-pydantic-ai-001`; license/notice declaration.
- [`README.md`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/README.md#L1) — `E-pydantic-ai-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pyproject.toml#L1) — `E-pydantic-ai-003`; manifest/build configuration.
- [`pydantic_ai_slim/pyproject.toml`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pyproject.toml#L1) — `E-pydantic-ai-004`; manifest/build configuration.
- [`pydantic_ai_slim/pydantic_ai/_agent_graph.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/_agent_graph.py#L1) — `E-pydantic-ai-005`; implementation.
- [`pydantic_ai_slim/pydantic_ai/agent/__init__.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/agent/__init__.py#L1) — `E-pydantic-ai-006`; implementation.
- [`pydantic_ai_slim/pydantic_ai/mcp.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/mcp.py#L1) — `E-pydantic-ai-007`; implementation.
- [`pydantic_ai_slim/pydantic_ai/durable_exec/__init__.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/durable_exec/__init__.py#L1) — `E-pydantic-ai-008`; implementation.
- [`pydantic_ai_slim/pydantic_ai/durable_exec/_base.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/durable_exec/_base.py#L1) — `E-pydantic-ai-009`; implementation.
- [`pydantic_ai_slim/pydantic_ai/durable_exec/_capability_operation.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/durable_exec/_capability_operation.py#L1) — `E-pydantic-ai-010`; implementation.
- [`tests/test_usage_limits.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/tests/test_usage_limits.py#L1) — `E-pydantic-ai-011`; test source; NOT_RUN.
- [`docs/testing.md`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/docs/testing.md#L1) — `E-pydantic-ai-012`; documentation/procedure.
- [`docs/tools.md`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/docs/tools.md#L1) — `E-pydantic-ai-013`; documentation/procedure.
- [`.github/workflows/ci-duration-report.yml`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/.github/workflows/ci-duration-report.yml#L1) — `E-pydantic-ai-014`; CI configuration; NOT_RUN upstream.
- [`pydantic_ai_slim/pydantic_ai/tools.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/tools.py#L1) — `E-pydantic-ai-015`; implementation.
- [`pydantic_ai_slim/pydantic_ai/usage.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/usage.py#L1) — `E-pydantic-ai-016`; implementation.
- [`pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_agent.py#L1) — `E-pydantic-ai-017`; implementation.
- [`pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_workflow.py`](https://github.com/pydantic/pydantic-ai/blob/a710693104df41d7b9ba1459b243667735b9641b/pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_workflow.py#L1) — `E-pydantic-ai-018`; implementation.
