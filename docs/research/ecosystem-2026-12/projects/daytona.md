# daytona: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded; shipped engine unavailable for open-source qualification.

Official documentation entry: [https://www.daytona.io/docs/](https://www.daytona.io/docs/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [daytonaio/daytona](https://github.com/daytonaio/daytona/tree/ec4c21b2d597091ac09ecc278f3bcc172575a987): `ec4c21b2d597091ac09ecc278f3bcc172575a987`, branch `main`, observed `2026-12-13T08:32:44.207041+00:00`. Archived flag: `True`; last pushed metadata: `2026-07-24T07:12:07Z`. GitHub latest-release metadata: `v0.190.0`. It does not version this HEAD snapshot. API license classification: `unavailable` (non-authoritative; see licensing below). Selected files: **1** of **3** enumerated blob paths. README evidence: `E-daytona-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Current public HEAD has only a landing README and ancillary metadata. README describes sandbox platform/control planes, but implementation is not present in this snapshot.

Primary language metadata: not classified. This is not an exhaustive language census.

## Security and permissions

Isolation, network limits and security claims are vendor documentation, not inspected enforcement or independently measured boundaries.

## Context, memory and agents

No source-based context handling qualification; sandbox files/processes are distinct from prompt context.

Snapshots/persistence advertised in README are documentary only at this pin.

Execution infrastructure/service, not a coding or orchestration framework.

## Installation, updates, requirements and dependencies

README says core development moved private in June 2026 and repository is no longer maintained; API archived=true.

Historical OCI/sandbox/backend/cloud components are described but unavailable in current source slice.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-021 | D | [`README.md:38`](https://github.com/daytonaio/daytona/blob/ec4c21b2d597091ac09ecc278f3bcc172575a987/README.md#L38) | Vendor isolation claim only; current core moved private. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Current HEAD contains no checked-in license; historical tag link is not current component clearance. Reuse BLOCKED pending exact artifact/license review.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Current implementation, runtime performance and current component licenses are BLOCKED; historical v0.190.0 license is linked but not assumed to license absent future code.

Consider replaceable sandbox-provider interface conceptually; no mandatory Daytona service and no reuse proposal.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/daytonaio/daytona/blob/ec4c21b2d597091ac09ecc278f3bcc172575a987/README.md#L1) — `E-daytona-001`; documentation/procedure.
