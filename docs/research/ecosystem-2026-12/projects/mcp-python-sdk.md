# mcp-python-sdk: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://modelcontextprotocol.github.io/python-sdk/](https://modelcontextprotocol.github.io/python-sdk/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk/tree/51a5962b1e246802a2cca54e8fdf81799c2a30fb): `51a5962b1e246802a2cca54e8fdf81799c2a30fb`, branch `main`, observed `2026-12-13T08:32:42.189637+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T11:10:49Z`. GitHub latest-release metadata: `v2.3.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **11** of **1747** enumerated blob paths. README evidence: `E-mcp-python-sdk-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python SDK implements client sessions, typed messages and server/auth components; current paths differ from older FastMCP examples.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

OAuth client, authorization provider and bearer middleware are explicit modules. Authentication does not grant safe filesystem/process permissions to server tools.

## Context, memory and agents

ClientSession negotiates and validates protocol data. Tool/resource relevance is host policy.

SDK session state is not a long-term memory or durable task checkpoint.

Client/server protocol library; application agents are external.

## Installation, updates, requirements and dependencies

Python >=3.11 manifest; no server or authentication endpoint launched.

HTTP/async/Pydantic and authorization libraries; external MCP servers are separately trusted.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/client/test_session.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/tests/client/test_session.py#L1) — `E-mcp-python-sdk-005`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-015 | I | [`src/mcp/client/session.py:396`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/client/session.py#L396) | Concrete SDK client session implementation. |
| CAP-018 | I | [`src/mcp/client/auth/oauth2.py:317`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/client/auth/oauth2.py#L317) | Concrete OAuth client provider. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root/manifest observed; connected servers retain independent licenses and service terms.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Selected session/auth code and tests were inspected, not executed. No claim all protocol revisions or auth flows are qualified.

Consider isolated MCP adapters, bounded tool schemas and credential-scoped connections.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/LICENSE#L1) — `E-mcp-python-sdk-001`; license/notice declaration.
- [`README.md`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/README.md#L1) — `E-mcp-python-sdk-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/pyproject.toml#L1) — `E-mcp-python-sdk-003`; manifest/build configuration.
- [`src/mcp/client/session.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/client/session.py#L1) — `E-mcp-python-sdk-004`; implementation.
- [`tests/client/test_session.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/tests/client/test_session.py#L1) — `E-mcp-python-sdk-005`; test source; NOT_RUN.
- [`src/mcp/server/auth/__init__.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/server/auth/__init__.py#L1) — `E-mcp-python-sdk-006`; implementation.
- [`src/mcp/server/auth/errors.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/server/auth/errors.py#L1) — `E-mcp-python-sdk-007`; implementation.
- [`src/mcp/server/auth/handlers/__init__.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/server/auth/handlers/__init__.py#L1) — `E-mcp-python-sdk-008`; implementation.
- [`src/mcp/client/auth/oauth2.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/client/auth/oauth2.py#L1) — `E-mcp-python-sdk-009`; implementation.
- [`src/mcp/server/auth/provider.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/server/auth/provider.py#L1) — `E-mcp-python-sdk-010`; implementation.
- [`src/mcp/server/auth/middleware/bearer_auth.py`](https://github.com/modelcontextprotocol/python-sdk/blob/51a5962b1e246802a2cca54e8fdf81799c2a30fb/src/mcp/server/auth/middleware/bearer_auth.py#L1) — `E-mcp-python-sdk-011`; implementation.
