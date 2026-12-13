# Architecture diagrams

All diagrams describe the **proposal**, not deployed services or implemented
security controls. Nine boxes inside the core are logical responsibility owners
in one trusted process. Arrows below show data/control collaborations, not code
imports; the static import proposal is in components.json. Rendered diagram
validation is not a native runtime, isolation or durability test.

## Local deployment and optional boundaries

```mermaid
flowchart TD
  U[User] --> C08
  D[Untrusted sources and package metadata] --> C03
  subgraph CORE[Trusted local core - one process]
    C08[C08 CLI and adapters] --> C01[C01 Kernel and project identity]
    C08 --> C05[C05 Task coordination]
    C05 --> C02[C02 Policy and admission]
    C05 --> C03[C03 Sources and context]
    C05 --> C04[C04 Package catalog]
    C05 --> C07[C07 Evidence and assurance]
    C03 --> C06[C06 State and continuity]
    C07 --> C06
    C09[C09 Distribution and doctor] --> C02
    C09 --> C06
  end
  C06 --> DB[(Per-project SQLite)]
  C06 --> A[(Owned artifact store)]
  C08 -. Inert handoff or later qualified transport .-> N[External AI client or model]
  C05 -. Later admitted actions only .-> W[Qualified isolated worker]
  W -. Narrow granted effects .-> R[Approved files network or processes]
```

Untrusted package/adapter code is never imported into CORE. D→C03 is bounded data
parsing through scoped file access, not automatic instruction authority. An external
client can act outside this collaboration; local gates do not enforce its whole host.

## Source acquisition and gate

```mermaid
sequenceDiagram
  participant U as User or client
  participant A as C08 Interface
  participant P as C02 Policy
  participant R as C03 Reader
  participant E as C07 Assurance
  participant S as C06 State
  U->>A: Inspect declared project and task
  A->>P: Request exact scoped resource action
  P-->>A: Allow deny or unresolved scope
  A->>R: Snapshot admitted sources and discovery scope
  R->>S: Record source identity and ordered page plan
  R-->>U: Bounded original pages with locators
  U-->>R: Observable sink or client receipts if available
  R->>E: Separate integrity emission delivery and active coverage
  alt Missing native scope or receipt
    E-->>U: Partial or blocked completeness claim
  else Fresh complete evidence in declared scope
    E->>S: Record scoped verification result
    E-->>U: Gate result with limits and reviewer identity
  end
```

Receipt availability is a condition, not an assumption. No arrow guarantees model
comprehension or complete semantic application. Source/context drift invalidates
current gate eligibility and prompts targeted reacquisition.

## Checkpoint publication

```mermaid
flowchart LR
  I[Intent and ownership fence] --> T[Write owned temp artifact]
  T --> F[Validate bytes and synchronize]
  F --> R[Atomic rename within filesystem]
  R --> B[Check fence sources and final artifacts]
  B --> C[Commit eligible generation reference]
  C --> V[Revalidate on restart]
  T -. Crash .-> X[Incomplete no eligible reference]
  R -. Crash before commit .-> O[Orphan owned artifact]
  C -. Missing artifact or source drift .-> Q[Block resume and reconcile]
```

SQLite commit does not include artifact files or external actions. Qualification
requires fault injection and actual platform sync/locking behavior. Unknown external
effects require idempotency/reconciliation; no diagram implies safe blind replay.

## Context economy without weaker qualification

```mermaid
flowchart LR
  M[Small bundle metadata] --> K[Minimal scoped selection]
  K --> I[Required instructions and source identities]
  I --> V[Validate current cache and provenance]
  V --> P[Budgeted context plan]
  P --> G[Unchanged mandatory gates]
  P --> O[Optional profile-specific exploration]
  O --> G
  G --> E[Evidence with native estimated or unavailable usage]
```

Budget exhaustion produces incomplete/blocked scope; it never deletes a mandatory
instruction, security check, test or independent review requirement.
