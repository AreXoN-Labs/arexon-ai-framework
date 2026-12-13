# acp: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://agentclientprotocol.com/](https://agentclientprotocol.com/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [agentclientprotocol/agent-client-protocol](https://github.com/agentclientprotocol/agent-client-protocol/tree/6cfd016aa671d049c7ae35a0354f09b68168050c): `6cfd016aa671d049c7ae35a0354f09b68168050c`, branch `main`, observed `2026-12-13T08:44:53.084027+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T18:34:34Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **6** of **325** enumerated blob paths. README evidence: `E-acp-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Agent Client Protocol specifies communication between interactive clients and coding agents, with versioned schemas and security documentation.

Primary language metadata: Rust. This is not an exhaustive language census.

## Security and permissions

Permission requests and client-side filesystem/process capabilities are protocol contracts, not proof either endpoint enforces OS confinement.

## Context, memory and agents

Session/prompt updates cross the client-agent boundary; instruction precedence remains implementation-specific.

Session load/update contracts do not guarantee durable storage or external side-effect rollback.

Client-agent interoperability, distinct from MCP tools and A2A agent collaboration.

## Installation, updates, requirements and dependencies

Specification/schema source, not a fully installed runtime. Both v1/v2 exist; selected assessment names v2 explicitly.

JSON-RPC/schema implementations and conforming clients/agents.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-042 | S | [`schema/v2/schema.json:102`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/schema/v2/schema.json#L102) | Agent-client session protocol schema. |
| CAP-020 | S | [`docs/protocol/v2/security.mdx:10`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/docs/protocol/v2/security.mdx#L10) | Client-agent permissions described normatively, not runtime enforced here. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root license observed in provenance; implementation SDKs and host engines have separate licenses.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Normative/source-schema analysis only; cross-host protocol conformance and compatibility NOT_RUN.

Consider optional client adapter so a future UI is independent of one coding agent, with capability negotiation.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/README.md#L1) — `E-acp-001`; documentation/procedure.
- [`LICENSE`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/LICENSE#L1) — `E-acp-002`; license/notice declaration.
- [`package.json`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/package.json#L1) — `E-acp-003`; manifest/build configuration.
- [`schema/v2/schema.json`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/schema/v2/schema.json#L1) — `E-acp-004`; schema/specification.
- [`schema/v2/meta.json`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/schema/v2/meta.json#L1) — `E-acp-005`; schema/specification.
- [`docs/protocol/v2/security.mdx`](https://github.com/agentclientprotocol/agent-client-protocol/blob/6cfd016aa671d049c7ae35a0354f09b68168050c/docs/protocol/v2/security.mdx#L1) — `E-acp-006`; documentation/procedure.
