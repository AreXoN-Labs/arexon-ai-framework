# Stages 01–06: research and design plan

Status: Stages 00–05 accepted and merged with qualification limits retained. Stage 06 BP01 is implemented for owner acceptance; BP02–BP08 remain NOT_RUN.
This document defines deliverables, not completed audits or approved architecture.

## Shared research contract

Pin every audited project to a repository URL, immutable revision, access date and
license. Resolve the exact ECC upstream and revision before auditing it; the name
alone is not a source. Inventory all upstream functionality, including optional,
platform-specific, deprecated and experimental components. Separate documented,
implemented, executable and independently verified capability evidence.

Use a feature ledger with these fields:

| Field | Required content |
| --- | --- |
| Identity | Stable feature ID, category and upstream name |
| Source | Repository, SHA, file/line or documentation locator |
| Behavior | Purpose, triggers, inputs, outputs and side effects |
| Boundaries | Permissions, trust model, data retention and failure handling |
| Dependencies | Runtime/tool requirements, platforms and integrations |
| Licensing | License, provenance, reuse constraints and required attribution |
| Verification | Tests, observed evidence, limitations and NOT_RUN reasons |
| Decision | Stage 01 historical five-way decisions retained; Stage 03 uses KEEP, IMPROVE, REPLACE, REMOVE, ADD, INTEGRATE, DEFER or RESEARCH with rationale |
| Design link | Proposed requirement, acceptance test and architecture decision |

Each discovered feature gets one decision; uncertainty stays explicit with a
provisional decision and unresolved question. Reconcile the ledger against each
upstream directory, manifest and documented capability so omissions are visible.
No sampling-only audit may claim complete ECC coverage.

| Decision | Meaning |
| --- | --- |
| KEEP | Preserve the useful behavior; reuse requires a separate license decision |
| IMPROVE | Preserve the purpose and specify a measurable improvement |
| REPLACE | Meet the need through a different, justified design |
| REMOVE | Exclude it with evidence and a recorded trade-off |
| ADD | Introduce a justified need missing from the audited baseline |
| INTEGRATE | Qualify an optional external contract instead of duplicating its engine |
| DEFER | Preserve a justified later candidate with prerequisites and limits |
| RESEARCH | Keep unresolved feasibility, rights or efficacy questions explicit |

## Stage 01 — Comprehensive ECC Audit

Inventory instructions/rules, commands, skills, agents and orchestration, hooks,
workflows, memory, context loading, checkpoints/recovery, evidence/verification,
quality gates, security, permissions, dependencies, MCP/tool integrations,
configuration, installation/update/uninstall, portability, diagnostics, telemetry,
token/cost accounting, testing, benchmarks, documentation and distribution.
Include every additional category discovered in the pinned source.

Deliver: source/license register, exhaustive component ledger, dependency and
trust-boundary analysis, reproducible qualification procedures, observed results,
gaps and initial KEEP/IMPROVE/REPLACE/REMOVE/ADD decisions. Do not copy private
adaptations or treat host-installed components as public upstream functionality.

Exit: independent review reconciles the ledger with the complete pinned upstream
inventory; every unexecuted behavior and provenance uncertainty is explicit.

## Stage 02 — Comprehensive Competitive AI Ecosystem Research

Select alternatives using documented criteria: functional overlap, activity,
openness, extensibility, security model and reproducibility. Research multiple
framework approaches and native AI clients; do not assume familiar brand names
are equivalent products. Pin revisions and licenses before comparison.

Deliver: selection rationale, source register, capability ledgers, installation
and permission models, strengths/limitations, comparable tasks and evidence.
Distinguish a missing feature from one that could not be verified.

Exit: independent source/license review and sufficient evidence to compare the
selected alternatives without claiming ecosystem-wide completeness.

## Stage 03 — Unified Functional Capability Matrix

Reconcile every accepted source entry into a typed many-to-many taxonomy with mapping or justified exclusion. Preserve source origins, component versus product boundaries and original qualification. Distinguish source evidence, partial target overlap and unobserved sample scope; an empty cell never proves absence. The owner explicitly expands Stage 03 to eight decisions: KEEP, IMPROVE, REPLACE, REMOVE, ADD, INTEGRATE, DEFER and RESEARCH. This supersedes the earlier five-way Stage 03 plan without rewriting historical source classifications.

The [current proposal](../research/unified-capabilities/README.md) covers 128 frozen input files, 10,865 records and 88 catalog entries. Deliver machine-readable catalogs, ECC/competitive matrices, provenance and exclusion registers, innovation candidates, on-demand package plans, client/OS compatibility hypotheses, dependency/priority/license decisions and architecture input. No feature, compatibility, license reuse or final module boundary is approved by catalog inclusion.

Define benchmark protocol before collecting comparative results: task correctness,
instruction compliance, context coverage, tokens/cost, elapsed time, regressions,
recovery, verification accuracy, security and installation reliability. Pin models,
clients, hardware, inputs and budgets; use repeated trials, scored outputs where
feasible, variance and failure reporting. Use licensed public or synthetic
fixtures. Do not select only favorable tasks or equate lower cost with correctness.

Deliver: matrix, requirement priorities, proposed acceptance tests, benchmark
protocol and unresolved risks. Superiority remains unproven until real benchmark
execution after implementation.

Exit: independent completeness review; owner accepts prioritized requirements.

## Stage 04 — System Architecture Design

The [current proposal](../architecture/system-design/README.md) contains complete allocations, technology alternatives, component/port/data/security contracts and 18 proposed ADRs. It retains all source limits. The owner accepted this architecture as the Stage 05 basis; no production implementation has begun.

Design module boundaries and adapter contracts from accepted requirements.
Evaluate language/packaging choices, instruction precedence, component discovery,
permissions, configuration isolation, state/evidence schemas, error propagation,
checkpoint consistency, cancellation, recovery, observability and portability.

Deliver: architecture document, diagrams, threat model, ADRs, compatibility policy,
migration strategy, resource model and rejected alternatives. Conceptual README
modules are inputs for evaluation, not preapproved implementation choices.

Exit: independent architecture/security review and explicit owner approval.
Core implementation stays blocked until this gate and Stage 05 are complete.

## Stage 05 — Technical Specification

Specify public interfaces, manifests, schemas, CLI behavior, lifecycle states,
permission contracts, dependency policy, error taxonomy, evidence formats,
acceptance criteria and test/benchmark plans. Map each requirement to an interface
and test. Define release and compatibility rules without promising unsupported
platforms or integrations.

Deliver: implementable specifications, traceability matrix, synthetic fixture
specification, work breakdown and qualification/release gates.

Exit: independent consistency review, no unresolved blocking design decisions and
owner acceptance of the implementation scope.

## Stage 06 — Implementation Foundation

Only after prior gates, implement the smallest approved vertical foundation:
repository/package layout, chosen build tooling, initial configuration validation,
minimal entry point and appropriate unit/integration/negative tests. Establish
reproducible development setup and extend existing CI rather than duplicating it.
The exact modules and language follow the accepted specification.

Deliver: source, developer setup, a real user quickstart, technical reference,
tests and actual results, dependency/licenses register, sanitized evidence, known
limitations, changelog, roadmap, PR, CI and independent review.

Exit: clean-environment execution of the approved slice, required checks passing,
review findings resolved or explicitly accepted and owner acceptance. Broader
runtime modules and comparative superiority claims remain separately gated.

## Delivery rule for every stage

Use the common [stage exit requirements](../development/workflow.md).
Update source/technical/user documentation as applicable, test results, report,
limitations, CHANGELOG, ROADMAP, checkpoint and PR. Record final-revision CI and an
independent review. Stop at required owner gates. Do not publish private host
instructions, datasets or infrastructure details in research evidence.

## Current Stage 05 design baseline

Stage 04 was owner-accepted and merged in PR #6 with PARTIAL qualification retained. The [Stage 05 specification](../specification/stage-05/README.md) and [implementation backlog](../specification/stage-05/implementation-backlog.csv) refine that architecture into exact contracts and eight reviewable Stage 06 packages. Stage 05 is PARTIAL / proposed. Stage 06 remains NOT_RUN until owner acceptance and authorization; no production implementation is included.

BP01 now has an actual [package/report](../reports/bp01.md) and [installation guide](../user-guide/installation.md). Earlier specification-only pending statements are historical. The current owner gate is BP01 acceptance before BP02.
