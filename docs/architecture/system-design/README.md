# Stage 04 system architecture proposal

Status: **PARTIAL / PROPOSED — owner acceptance required**. No production code,
installable framework, qualified native adapter or benchmark result is delivered.
Stages 00–03 were accepted in their confirmed scope; all unresolved limits remain.

The proposal uses **nine logical components in a local modular monolith**, one
authored core language (Python), embedded SQLite state, strict JSON contracts and
read-only TOML configuration. These are proposed choices, not qualified software.
Optional clients, models, protocols, execution confinement and a future dashboard
sit behind explicit ports. Components are not nine daemons, packages or sandboxes.

## Read and assess

1. [Source provenance](source-provenance.md), [system architecture](system-architecture.md), [component responsibilities](component-architecture.md),
   [diagrams](diagrams.md) and [technology selection](technology-selection.md).
2. [Data architecture](data-architecture.md), [security architecture](security-architecture.md),
   [threat model](threat-model.md), [context/token efficiency](context-token-efficiency.md),
   [evidence/verification](evidence-verification.md) and [memory/recovery](memory-recovery.md).
3. [Extensions](extension-architecture.md), [compatibility](compatibility-architecture.md),
   [installation](installation-architecture.md), [user experience](user-experience.md) and
   [Foundation/MVP](foundation-mvp.md).
4. [18 proposed ADRs](adrs/README.md), [requirements traceability](requirements-traceability.md),
   [testing](testing-architecture.md), [benchmarks](benchmark-architecture.md),
   [limits](known-limitations.md), [completeness](completeness.md) and [review](review.md).

The JSON/CSV registers hold all 88 catalog entries (87 candidates plus one branding
exclusion), 28 innovation views, 21 package families, 334 accepted prerequisites,
69 potential compatibility cells and 17 Foundation/MVP contracts. Every behavior
has an accountable owner, interfaces, proposed acceptance test and source identity.
The [input manifest](input-manifest.json) freezes all 179 tracked public files at
`d895ffa49f9241dfe69c4b35665703df87e4f204`; provenance continues through Stage 03
into the original ECC and 41-project evidence, not just summary reports.

## Boundary of acceptance

The owner may accept this design for later specification. Stage 05 must still
resolve exact schemas/CLI grammar, versions, package/build details, platform and
resource qualification. Core implementation is not authorized by this document.
No unknown rights, unexecuted tests or historical PARTIAL/BLOCKED/NOT_RUN become
PASS through architecture mapping. All performance/token benefits are hypotheses.
