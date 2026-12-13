# Technical specification

## Scope and actors

A local user operates a standalone offline CLI to bind a project, inspect sources
and package metadata, prepare a task/context manifest and assess actual evidence.
The task author, source owner, local operator, observer and independent reviewer
are separate roles with explicit assurance. A name in JSON is not authenticated
identity. Optional external clients, model endpoints, workers and services need
separate admission. No private/global framework is a runtime dependency.

C01 owns immutable typed values, errors and project identity; C02 admission/rights;
C03 sources/reader/context; C04 bundle metadata; C05 task/decision coordination;
C06 state/artifacts; C07 evidence/verification/telemetry; C08 CLI/adapters; C09
bootstrap/distribution/diagnostics. Use the accepted component/import boundaries;
do not create one engine per command, schema, skill, agent or measurement type.

## Normative interfaces

[port-contracts.csv](port-contracts.csv) specifies every accepted P01–P22 by exact
method, closed request schema, result type, authorization, read/write set, commit,
retry/idempotency, generation conflict, cancellation and error boundary. These are
in-process ports in MVP, not a public network API. A response is an OperationEnvelope
with bounded typed records/diagnostics; no open generic payload bypasses schemas.
[24 record contracts](contract-register.csv) and [schemas](schemas/contracts.schema.json)
are the shared data model; port methods never turn imported data into a trusted
process-local capability. Repository write ports are internal role-bound calls,
not a general-purpose CLI/RPC for setting task/evidence states.

Every request carries format version, operation ID, declared project scope and a
bounded deadline. The caller must enforce parent reservations/actual grants before
optional work. Timeout is not rollback: before commit, abort owned uncommitted state;
after commit/effect, report actual identity and unknown acknowledgment separately.
No database lock is held while awaiting a model, human, network or independent review.

## Version and lifecycle policy

Format `1.0` is closed: unknown mandatory fields/types/versions reject, never silently
discard. Incompatible semantics require a new major, explicit negotiation and a
migration plan. Optional future extension namespaces need a separately versioned
schema; v1 does not accept arbitrary property bags. Software uses SemVer only when
actually released. Record revisions start at 1 and advance through CAS, not by
importing an arbitrary larger revision. Logical IDs are random opaque identifiers,
not secrets, grants or evidence of authenticity.

Claims are not a single boolean: declared, execution-observed, evidence-supported
and independently verified scope are separate observations. PASS/PARTIAL/FAIL/
BLOCKED/NOT_RUN attach to the exact check, inputs and limitations. Task transitions
are PLANNED→STARTED/CLAIMED/BLOCKED, then OBSERVED only from an admitted observer,
VERIFIED only through fresh mandatory evidence/review criteria. Failure/cancellation
and UNKNOWN_EFFECT stay explicit. An imported `VERIFIED`/`CURRENT`/`ALLOW_OBSERVED`
record is a claim requiring revalidation, not permission to set current eligibility.

## First useful slice and exclusions

BP01 delivers a locally installable reviewed CLI/bootstrap with runtime diagnostics;
BP02–BP04 establish Foundation; BP05–BP07 establish eight MVP behaviors; BP08 supplies
integrated release evidence. The first complete example uses original synthetic
research/documents/data/business and software fixtures, with no paid/native call.
A user can inspect/prepare partial work before all 17 contracts are completed.

Arbitrary execution, native Codex supervision, remote protocols, semantic-memory
engines, full durable workflow replay, automatic updates, GUI and the whole skill
library are future boundaries. Their specification/admission does not block authoring
the independent core. No production implementation or Stage 06 work starts here.
