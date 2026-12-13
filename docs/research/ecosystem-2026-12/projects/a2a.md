# a2a: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://a2a-protocol.org/](https://a2a-protocol.org/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [a2aproject/A2A](https://github.com/a2aproject/A2A/tree/36bf3f4f95186af959b7af350ae262d1b58ceb0c): `36bf3f4f95186af959b7af350ae262d1b58ceb0c`, branch `main`, observed `2026-12-13T08:44:54.083586+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T10:41:54Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **4** of **158** enumerated blob paths. README evidence: `E-a2a-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Agent2Agent specification and protobuf define discovery/capabilities and task/message exchange among remote agents.

Primary language metadata: Shell. This is not an exhaustive language census.

## Security and permissions

Authentication/authorization and remote-agent identity must be implemented by endpoints; protocol interoperability does not authorize delegation or secret sharing.

## Context, memory and agents

Message/task artifacts carry context between agents; minimize and redact cross-boundary payloads.

Task lifecycle/status is distinct from internal checkpoint storage and semantic memory.

Agent-agent contracts, distinct from client UI protocol ACP and MCP tool calls.

## Installation, updates, requirements and dependencies

Normative specification and protobuf selected; no server/SDK or conformance suite run.

Transport/schema implementations, remote identity/authentication and application tools.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-041 | S | [`specification/a2a.proto:167`](https://github.com/a2aproject/A2A/blob/36bf3f4f95186af959b7af350ae262d1b58ceb0c/specification/a2a.proto#L167) | Agent-to-agent task/message schema. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root Apache-2.0 observed; remote agent implementations and services remain separately licensed.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Specification evidence only; no claim distributed agents are mutually trustworthy or replay-safe.

Consider optional remote-agent contracts with explicit ownership, cancellation and evidence handoff.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/a2aproject/A2A/blob/36bf3f4f95186af959b7af350ae262d1b58ceb0c/README.md#L1) — `E-a2a-001`; documentation/procedure.
- [`LICENSE`](https://github.com/a2aproject/A2A/blob/36bf3f4f95186af959b7af350ae262d1b58ceb0c/LICENSE#L1) — `E-a2a-002`; license/notice declaration.
- [`specification/a2a.proto`](https://github.com/a2aproject/A2A/blob/36bf3f4f95186af959b7af350ae262d1b58ceb0c/specification/a2a.proto#L1) — `E-a2a-003`; schema/specification.
- [`docs/specification.md`](https://github.com/a2aproject/A2A/blob/36bf3f4f95186af959b7af350ae262d1b58ceb0c/docs/specification.md#L1) — `E-a2a-004`; documentation/procedure.
