# Implementation readiness report

## Accepted trusted local macOS amendment (SM-01)

For reviewed own code on macOS arm64, [SM-01 S1–S8](../../planning/local-macos-mvp-simplification.md)
is the effective DEV-LOCAL / MVP-MACOS-ASSISTED applicability amendment accepted
by the owner on 2026-12-14. It takes precedence over broader isolation, whole-launch
inventory and all-platform prerequisites below **only in this bounded scope**.
Reuse the retained Python3.14.11 and current Codex/macOS permissions. No second
Seatbelt wrapper, VM or remote runner is required. Platform refusal still stops
the dependent action; no escalation, alternate executor or denied-operation retry.
Explicit C02/C03 roots/actions, C09 ownership/integrity and C06 metadata-only
transactions remain mandatory. No untrusted executable extensions are admitted.

The first candidate requires all197reference methods, installed52BP04 cases, full
BP01–BP03 regression, actual BP05 FILE/page/cache/state/lifecycle negatives and
independent review. Required missing/skipped/blocked tests cannot produce PASS;
only predeclared OS-specific N/A is applicable. Qualify macOS independently; keep
other-platform, provenance, redistribution and public-release gates open.
Assisted hybrid use does not change formal selection criteria. Quality/time-only
real comparison is allowed with equivalent observed arm conditions and preparation
time included. Missing actual token/child counts remain UNAVAILABLE; no token
savings or complete cost comparison follows. Delivery, complete read and use are
separate observations. Existing stronger public/untrusted requirements and history
remain below; this amendment does not qualify every planned capability.


Overall: **PARTIAL**. The design is concrete enough to begin the bounded independent
core after owner acceptance/Stage 06 authorization. This is not a released product,
qualified Python artifact, native adapter or completed Foundation/MVP requirement.

| Boundary | Status | Required evidence / consequence |
| --- | --- | --- |
| Accepted architecture | PASS in decision scope | Owner accepted PR #6 exact head; nine owners/22 ports/18 ADRs retained; qualification PARTIAL |
| Specification consistency | PASS within recorded finite checks | [Verification](verification.md); source/contract/backlog checks do not prove product behavior |
| Start BP01 source work | BLOCKED pending owner gate | Owner acceptance of Stage 05 and explicit Stage 06 instruction; no additional research phase required |
| Execute build backend | BLOCKED until package intake | Exact pinned artifact bytes, digest, transitive build inputs, license/notices and isolated build admission before execution |
| Release BP01 on an OS | NOT_RUN | Trusted pre-policy runtime/bootstrap/import/loader proof, install/uninstall and negative canaries on that actual OS |
| Foundation/MVP release | NOT_RUN | All 17 original criteria plus prerequisites and BP08 integrated evidence, not merely package unit tests |
| Python/SQLite runtime matrix | NOT_RUN | Exact admitted artifacts on each claimed branch/platform; local DDL experiment is not that qualification |
| Native Codex / ECC execution | BLOCKED | Whole-launch ambient inventory, current rights and qualified outer child-tree isolation; independent core is unaffected |
| Other clients, GUI, automatic updates, full workflow replay | NOT_RUN | Future separately admitted features, not core-start gates |
| Native telemetry / hard token-spend ceiling | PARTIAL availability | Unknown observations remain null; an unobservable client cannot support hard spend claims |

## First implementation package and order

BP01 builds the smallest useful installable CLI with --version, doctor runtime
and status runtime, without SQLite/project/model dependencies at startup. It must
qualify startup before C02 exists, not defer the trust boundary to later policy.
Use BP01 → BP02 → BP03 → BP04 → BP05 → BP06 → BP07 → BP08. Each package is a small separately
reviewable PR with exact files, contracts, negative tests, evidence and rollback
listed in [the backlog](implementation-backlog.csv). Do not wait for all 87 candidates.
No package may claim a full UCF just from an early subset; BP08 verifies integration
and all source prerequisites. Broader packages may be subdivided into reviewable
commits without adding logical components or changing accepted requirements.

## Remaining technical and legal limits

The proposed runtime patch floors/build backend are dated candidates, not installed
or fully supply-chain qualified artifacts. Stdlib SQLite is optional and its linked
version differs by distributor. macOS/Windows/Linux path/loader/durability details
need per-platform evidence; unsupported behavior must report UNSUPPORTED. No Python
process by itself isolates arbitrary native tools. Imported approval/review/eligibility
records remain claims. Hashes prove identity, not source truth, authority or safety.

Native effective discovery overrides cannot currently be fully attested; the scope
of the instruction-acquisition evidence is global defaults only. No global installation
is changed to address this limit. Runtime candidate execution, earlier upstream
SLSA failure, semantic research completeness and mixed/unknown third-party rights
are retained. Independently authored core/specification may proceed without copying
external code; future reuse/integration requires separate exact-component intake,
attribution and redistribution decisions. See [source evidence](evidence-register.csv)
and accepted [license decisions](../../research/unified-capabilities/licensing-decisions.md).

Parallel targeted research may resolve native configuration, release/runtime artifact
intake, platform paths/loader behavior, exact telemetry and later integrations. It
cannot silently expand MVP or block safe independent source authoring. Stage 06
starts only after the owner gate. No production implementation is included here.
