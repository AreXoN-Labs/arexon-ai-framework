# Architecture design input — decisions deliberately open

This document is input to Stage 04, **not an approved architecture**. The 28 owner
areas are lenses over shared behaviors, not a prescribed module list. Language,
packaging, deployment, persistence, execution backend, protocols and public APIs
remain open; Python research tooling does not choose Python for the framework.

```mermaid
flowchart LR
  Inputs[Accepted sources and owner requirements] --> Roles[Typed source relations and limits]
  Roles --> Contracts[Proposed observable behavior and tests]
  Contracts --> Questions[Architecture tradeoffs and threat model]
  Questions --> Gate[Independent review and owner design gate]
```

| Design question | Required evidence/decision before implementation |
| --- | --- |
| What is the smallest independent core? | Challenge nine foundation/eight MVP contracts; avoid module-per-name design and mandatory host/service coupling |
| Where does native instruction authority end? | Effective settings and hierarchy/discovery/delivery boundaries; unknown native state must remain explicit |
| How do policy and OS enforcement compose? | Per-client/backend/OS trust model, denied-action fixtures and no silent unsafe fallback |
| What is stored and how is recovery bounded? | Versioned schemas, atomic durable publication, effect IDs, reconciliation, concurrency and retention/deletion |
| What constitutes evidence and completion? | Separate observation/integrity from truthful artifact/effect checks and independent reviewer scope; no universal truth oracle |
| How is context budgeted? | Source provenance, active constraints, optional transforms, measured/estimated/unknown telemetry and on-demand package conflicts |
| Which extensions/adapters are admitted? | Versioned contracts, rights/grants, failure/cancellation/compatibility tests; unknown/paid/proprietary services remain optional |
| How are clients and UI separated? | Universal contracts with independently qualified client protocols; optional UI cannot weaken policy or replace usable CLI |
| What is a feasible first implementation slice? | A bounded platform/client/backend/task set with clean-environment tests; later phases may be reduced or resequenced |

Resolve contradictory requirements and unsafe or excessive dependency coupling in
ADRs with alternatives and test consequences. Preserve raw provenance and the source
relationships when splitting/merging requirements; do not claim a reference project
implements a stronger target merely because both use a similarly named component.
Stage 05 must specify testable interfaces after architecture acceptance. No core
module, hook, observer, package, service or runtime execution is implemented here.
