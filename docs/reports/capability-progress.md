# Product capability progress

**Trusted local macOS Alpha candidate. Original full-capability criteria remain tracked separately.**

The denominator is the87 planned product capabilities from the approved
[catalog](../research/unified-capabilities/capability-catalog.csv). Original
IDs are retained: UCF-087 is the one approved REMOVE entry; UCF-088 remains
included. Tests, contracts, components, aliases and submechanisms add no rows.

The [CSV register](capability-progress.csv) is manually maintained; the
[JSON register](capability-progress.json) and these tables are derived by
`python3 -B tools/check_capability_progress.py --write`.

## Implementation status

- NOT_STARTED: no product implementation work attributed to this capability.
- IN_PROGRESS: attributed implementation is under active development/review.
- IMPLEMENTED: all specified behavior coded; mandatory qualification pending.
- VERIFIED: all original acceptance criteria met in explicitly qualified scope, with independent review.
- PARTIAL: a bounded implemented subset exists; original scope remains incomplete.
- BLOCKED: no further attributed implementation can proceed because of a named prerequisite.

A blocked platform does not automatically make the whole capability BLOCKED.
Package acceptance does not close a UCF: the approved BP08 integration gate
and the original criteria remain applicable. BP01 closes no UCF. There is
no fabricated aggregate percentage of completion.

| Phase | Total | NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | PARTIAL | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 20 (22.99%) | 61 (70.11%) | 0 (0.00%) | 0 (0.00%) | 6 (6.90%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 3 (33.33%) | 0 (0.00%) | 0 (0.00%) | 6 (66.67%) | 0 (0.00%) |
| MVP | 8 | 0 (0.00%) | 8 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 2 (6.25%) | 30 (93.75%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 8 (33.33%) | 16 (66.67%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 1 (50.00%) | 1 (50.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 8 (72.73%) | 3 (27.27%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## Alpha scope

- SM01_CORE covers the bounded installation, guidance, integrity and assurance needed for the local candidate.
- OPTIONAL_LOCAL provides opt-in behavior in the supported local scope.
- PUBLIC_MACOS_PREREQUISITE tracks the outstanding public macOS delivery scope.
- DEFERRED rows can mature after this local candidate.

| Scope | Count |
| --- | ---: |
| SM01_CORE | 18 |
| OPTIONAL_LOCAL | 36 |
| PUBLIC_MACOS_PREREQUISITE | 1 |
| DEFERRED | 32 |

The CSV and JSON identify native inheritance and observed practical behavior
on separate axes. `OBSERVED_BOUNDARY` refers to an actual supported
slice. `HISTORICAL_BOUNDED` references earlier evidence. `UNKNOWN`
means practical effectiveness lacks sufficient evidence.


## Functional qualification (separate axis)

PASS requires full original criteria in declared scope; positive subset tests
and green CI jobs do not qualify an entire capability. NOT_RUN means the
capability was not functionally qualified; it is not a failure or a pass.
SM-01 admits the tested trusted local macOS assisted subset;
global/native/platform qualification remains PARTIAL/HOLD and FS-P03-B BLOCKED.
Percentages use each phase denominator and independent rounding.

| Phase | Total | NOT_RUN | PARTIAL | BLOCKED | FAIL | PASS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 20 (22.99%) | 67 (77.01%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| MVP | 8 | 0 (0.00%) | 8 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 2 (6.25%) | 30 (93.75%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 8 (33.33%) | 16 (66.67%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 1 (50.00%) | 1 (50.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 8 (72.73%) | 3 (27.27%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## Platform qualification (separate axis)

Each platform status covers only the bounded source/package observations
listed per original ID. No full capability or platform support is claimed.
Windows NTFS state and pinned SQLite 3.55.0 have scoped BP04 evidence.
See the [public verification record](public-status.md#tests-and-performance)
for the integrated hosted gate and remaining platform regressions.

### linux

| Phase | Total | NOT_RUN | PARTIAL | BLOCKED | FAIL | PASS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 78 (89.66%) | 6 (6.90%) | 3 (3.45%) | 0 (0.00%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 6 (66.67%) | 3 (33.33%) | 0 (0.00%) | 0 (0.00%) |
| MVP | 8 | 8 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 32 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

### macos

| Phase | Total | NOT_RUN | PARTIAL | BLOCKED | FAIL | PASS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 20 (22.99%) | 57 (65.52%) | 0 (0.00%) | 0 (0.00%) | 10 (11.49%) |
| Foundation | 9 | 0 (0.00%) | 4 (44.44%) | 0 (0.00%) | 0 (0.00%) | 5 (55.56%) |
| MVP | 8 | 0 (0.00%) | 5 (62.50%) | 0 (0.00%) | 0 (0.00%) | 3 (37.50%) |
| Alpha | 32 | 2 (6.25%) | 28 (87.50%) | 0 (0.00%) | 0 (0.00%) | 2 (6.25%) |
| Beta | 24 | 8 (33.33%) | 16 (66.67%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 1 (50.00%) | 1 (50.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 8 (72.73%) | 3 (27.27%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

### windows

| Phase | Total | NOT_RUN | PARTIAL | BLOCKED | FAIL | PASS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 78 (89.66%) | 9 (10.34%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| MVP | 8 | 8 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 32 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## ECC parity (separate axis)

The1644-entry [ECC ledger](ecc-parity-progress.csv) is the source of each
capability association count and parity status. Many-to-many source counts
are not additional product features and must not be summed as unique rows.
All87 capability associations currently remain NOT_RUN for parity; zero
qualified routes or accepted exclusions. The Stable1.0 gate is BLOCKED.

| Phase | Total | NOT_RUN | PARTIAL | BLOCKED | FAIL |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 87 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Foundation | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| MVP | 8 | 8 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 32 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## Update and evidence rules

Update all87 rows after every implementation package, preserving original
IDs, phase assignments, evidence and unresolved scope. Record only actual
changes; a new test or mechanism cannot create a capability. Evidence paths
point to package reports and original acceptance locators. The validator
checks identity/counts/enums/derived tables, not truth of semantic claims.
Any promotion to IMPLEMENTED or VERIFIED needs explicit full-criteria
evidence and independent review, plus an exact source/artifact/platform
scope. Qualification PASS additionally requires an acceptance record.

[BP04 report](bp04.md) · [limitations](foundation-limitations.json) ·
[workflow](../development/workflow.md)
