# System architecture

Status: **PROPOSED / PARTIAL**. Design goal: a free independent MIT framework for
research, documents, data, business workflows and software work; optional AI access
may have its own costs and terms. No provider, editor, hosted control plane,
subscription, account, global skill installation or private project is required by
the offline core. See [ADRs 001–003](adrs/README.md) and [source evidence](evidence-register.csv).

This document records the system design baseline. See the
[public verification record](../../reports/public-status.md#lite-execution) for
the accepted Lite execution path and its observed implementation limits.

## Deployment and responsibility

One trusted per-user CLI application loads original vetted core modules. It uses
small domain records and abstract ports, with dependencies wired at the composition
root. This reduces lifecycle, network, packaging and debugging overhead while
leaving nine accountable areas. Network services, a message broker, vector database,
background observer and a separate frontend are absent from the initial delivery.
One process is not crash isolation, a policy reference monitor for unrelated host
actions, or an OS sandbox. A bug in trusted code can affect the whole process.

C01 owns kernel/project identities and port types; C02 policy/admission; C03 sources
and context; C04 package metadata/lifecycle; C05 task/execution coordination; C06
state/continuity; C07 evidence/assurance; C08 CLI/adapters; C09 distribution/doctor.
[Components](components.json) and [22 conceptual ports](interfaces.json) state exact
responsibilities and limits. These ports are design contracts, not Stage 05 wire
schemas or implemented APIs. Future isolated workers never import untrusted package
code into the core. Remote adapters are optional separately qualified integrations.

## End-to-end behavior

A request identifies a project and desired operation. The CLI parses strict data,
resolves a scoped project handle, asks policy for exact resource/action admission,
freezes source/config identities, checks prerequisite evidence and constructs an
inert task/context plan. The assurance layer records what was actually observed,
not what an agent said. Independent checks and scoped reviewer observations can
support a gate decision. A denied/unknown prerequisite leaves a bounded error or
PARTIAL/BLOCKED result, without automatic repair, installation or authority gain.

An optional later execution path reserves usage/resources, validates approval and
ownership against current digests, requires a qualified backend, journals intent,
launches an isolated worker and reconciles effects. Cancellation does not undo a
completed effect; unknown acknowledgment stops replay. Native-client actions that
occur outside this path remain outside AreXoN enforcement and must be labeled so.

## Evolution, scaling and maintenance

The [Foundation/MVP](foundation-mvp.md) qualifies one useful offline vertical slice
before any execution engine, memory service, GUI or complete package library.
Later accepted candidates map to shared owners, optional integrations or future
extensions. Stage 03's large Alpha/Beta cohorts are inventories to sequence, not
single releases. Add a worker/service only after a measured bottleneck, fault-
isolation requirement or independently qualified trust boundary justifies its cost.

Scale initially through bounded streaming, indexed local queries, per-project
state, incremental invalidation and backpressure. SQLite has one writer at a time;
multiple simultaneous CLI processes still require transactions and conflict/fence
checks. Multi-device synchronization, multi-tenant hosting and distributed scheduling
are future candidates, not properties of the initial monolith. No latency, memory,
token savings, correctness or operating-system support is claimed before tests.

## Dependency discipline

Accepted requirement prerequisites are a separate graph from code imports.
[334 allocations](dependency-allocation.csv) retain every accepted edge, including
within-owner relationships; collapsing components never erases a prerequisite.
C01 depends on no concrete service. Domain services depend on C01 abstract ports;
C08's composition root supplies concrete repositories, policy and other services.
C06 does not call C07/C02 concretions to create import cycles; it accepts validated
process-local scope tokens and writes typed records through injected ports.
External JSON cannot construct a trusted grant. This is a trusted-code discipline,
not protection against arbitrary Python code already executing in the core.

Architectural validation checks declared import acyclicity and mapping identity.
Implementation-time static checks and cross-boundary negative tests must later
verify that code actually follows this proposal.
