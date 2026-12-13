# mcp-spec: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://modelcontextprotocol.io/](https://modelcontextprotocol.io/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [modelcontextprotocol/modelcontextprotocol](https://github.com/modelcontextprotocol/modelcontextprotocol/tree/f440e1ea5997b8d47a736435652f99ccb7b5eeed): `f440e1ea5997b8d47a736435652f99ccb7b5eeed`, branch `main`, observed `2026-12-13T08:32:42.061983+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T04:03:05Z`. GitHub latest-release metadata: `2026-07-28`. It does not version this HEAD snapshot. API license classification: `NOASSERTION` (non-authoritative; see licensing below). Selected files: **10** of **1071** enumerated blob paths. README evidence: `E-mcp-spec-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Protocol specification and versioned TypeScript schema define client/server capability negotiation, tools, resources and prompts. This assessment uses the 2026-07-28 files within the pinned repository.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Authorization/security-considerations describe trust boundaries; protocol conformance is not evidence that a server is safe or that tools are sandboxed.

## Context, memory and agents

Resources/prompts and server-supplied instructions cross a data-to-instruction trust boundary; hosts decide relevance and precedence.

Transport/session concepts do not by themselves define durable user memory.

Tool/resource protocol, distinct from ACP client-agent and A2A agent-agent contracts.

## Installation, updates, requirements and dependencies

Standard rather than an installable host. Actual SDK implementations negotiate specific revisions.

JSON-RPC, transport/authentication mechanisms and SDK implementers.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-016 | S | [`docs/specification/2026-07-28/server/tools.mdx:2`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/server/tools.mdx#L2) | Server tool interface defined by standard, not executed. |
| CAP-018 | S | [`docs/specification/2026-07-28/basic/authorization/index.mdx:2`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/basic/authorization/index.mdx#L2) | Versioned authorization contract. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root LICENSE declares an MIT-to-Apache-2.0 transition: new code/specification contributions and consented relicensing use Apache-2.0; non-specification documentation uses CC-BY-4.0; earlier contributions without relicensing consent retain MIT. Contribution-level attribution/consent is unresolved; no blanket MIT or Apache reuse clearance.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No interoperability, authorization attack or reference-server run; normative text is specification evidence only.

Consider protocol adapters with schema/version negotiation, explicit trust and tool-level policy.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/LICENSE#L1) — `E-mcp-spec-001`; license/notice declaration.
- [`README.md`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/README.md#L1) — `E-mcp-spec-002`; documentation/procedure.
- [`package.json`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/package.json#L1) — `E-mcp-spec-003`; manifest/build configuration.
- [`schema/2026-07-28/schema.ts`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/schema/2026-07-28/schema.ts#L1) — `E-mcp-spec-004`; schema/specification.
- [`docs/specification/2026-07-28/architecture/index.mdx`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/architecture/index.mdx#L1) — `E-mcp-spec-005`; documentation/procedure.
- [`docs/specification/2026-07-28/server/prompts.mdx`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/server/prompts.mdx#L1) — `E-mcp-spec-006`; documentation/procedure.
- [`docs/specification/2026-07-28/server/resources.mdx`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/server/resources.mdx#L1) — `E-mcp-spec-007`; documentation/procedure.
- [`docs/specification/2026-07-28/basic/authorization/index.mdx`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/basic/authorization/index.mdx#L1) — `E-mcp-spec-008`; documentation/procedure.
- [`docs/specification/2026-07-28/basic/authorization/security-considerations.mdx`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/basic/authorization/security-considerations.mdx#L1) — `E-mcp-spec-009`; documentation/procedure.
- [`docs/specification/2026-07-28/server/tools.mdx`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/f440e1ea5997b8d47a736435652f99ccb7b5eeed/docs/specification/2026-07-28/server/tools.mdx#L1) — `E-mcp-spec-010`; documentation/procedure.
