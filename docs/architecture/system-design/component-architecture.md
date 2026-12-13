# Component architecture

All components are proposed logical owners, not independent runtimes or security sandboxes.

## C01 — Kernel and project identity

Versioned value objects, typed error/result envelopes, project identity/root references and abstract ports.

No model, database driver, network, arbitrary command dispatch or plugin import in the domain kernel.

Owned records: ProjectRef, TaskRef, OperationRef, SourceRef, ResultEnvelope.

Ports: P01 ProjectScope, P02 TypedEnvelope.

Static imports: none. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C02 — Policy and admission

Resource/action grants, digest-bound trust/approval, rights intake, scoped credentials, publication admission.

Authorization is separate from authentication, component trust, host policy and OS confinement. No permission from Markdown or self-reported identity.

Owned records: PolicyDecision, AdmissionReceipt, ApprovalScope, RightsRecord.

Ports: P03 PolicyDecision, P04 AdmissionAndRights, P21 CredentialBoundary.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C03 — Sources and context

Discovery/hierarchy, immutable snapshots, Smart Reader, active constraints, selective retrieval, context budgets and transformation provenance.

Source integrity, emitted bytes, delivered text and observed application are different claims. Retrieved content cannot elevate authority.

Owned records: SourceSnapshot, AcquisitionPlan, DeliveryReceipt, ContextManifest.

Ports: P05 SourceSnapshot, P06 InstructionAcquisition, P07 ContextPlan.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C04 — Package catalog and lifecycle

Skill/agent/recipe metadata, dependency planning, demand-driven selection, conflicts and curated profiles.

Declarative content only in trusted process; no package code import or automatic activation. Generic owned file installation uses C09 contracts.

Owned records: BundleManifest, DependencyPlan, ActivationPlan.

Ports: P08 BundlePlan.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C05 — Task and execution coordination

Task/decision state transitions; future bounded workflows, delegated ownership, tools, hooks, cancellation and OS backend requests.

MVP handles inert task records/recipes only. Untrusted execution requires qualified out-of-process confinement, grants and cancellation; no fallback to unrestricted execution.

Owned records: TaskPlan, ActionIntent, EffectRecord, CancellationState.

Ports: P09 TaskLifecycle, P10 ExecutionBoundary.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C06 — State and continuity

Project SQLite repositories, owned artifact storage, checkpoint publication/reconciliation, future history/memory, retention and migrations.

One database per project, local qualified filesystem. Database atomicity does not cover artifacts; immutable identity does not override deletion/privacy duties.

Owned records: StateGeneration, ArtifactRef, CheckpointManifest, RetentionReceipt.

Ports: P11 ProjectRepository, P12 ArtifactAndCheckpoint, P13 RetentionAndMigration.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C07 — Evidence and assurance

Operation journal, requirements/evidence links, independent verification/review, completion gates, measurements and future evaluation/benchmark/export.

Integrity and an agent claim are not proof of truthful execution; local gates cannot prevent arbitrary actions by an external host.

Owned records: EvidenceRecord, VerificationResult, GateDecision, UsageObservation.

Ports: P14 EvidenceJournal, P15 VerifyAndGate, P16 UsageAndTelemetry, P22 BenchmarkExperiment.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C08 — Interfaces and compatibility adapters

CLI composition root, optional client/model/protocol connectors, future GUI and negotiated capability descriptors.

Untrusted adapter implementations never import into the kernel. A transport receipt or protocol handshake is not native support, billing accuracy or host-wide enforcement.

Owned records: CommandRequest, AdapterCapabilities, TransportReceipt, ClientObservation.

Ports: P17 AdapterNegotiation, P18 ClientTransport.

Static imports: C01, C02, C03, C04, C05, C06, C07, C09. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## C09 — Distribution and diagnostics

Per-user app delivery, ownership receipts, read-only doctor and future guarded install/update/uninstall/repair.

No auto hooks, global client edits, runtime install, self-update or network contact during inspection. No current installers exist.

Owned records: ArtifactManifest, InstallPlan, OwnershipReceipt, DiagnosticResult.

Ports: P19 InstallAndUpdatePlan, P20 Doctor.

Static imports: C01. Runtime collaborators are supplied through C01 ports; imports are not a permission grant.

Failure contract: malformed data is rejected before effects; denial/unknown/drift/conflict stay explicit. Writes require exact scoped ownership, expected generation and a fresh policy decision. Partial evidence never produces a qualified completion result.

## Coordination, hooks and agent roles

C04 owns agent manifests and selection; C05 owns later delegation, exclusive task
ownership, bounded concurrency and cancellation. C03 filters child context; C02
bounds grants; C06 stores checkpoints; C07 records child usage/results and independent
review. Role names do not create permissions or a new runtime per persona.

C05 owns a single lifecycle state machine for later workflows, graph transitions,
hooks and schedules. A critical hook's denial/error/timeout blocks its protected
operation; advisory behavior must be explicitly declared. An asynchronous hook is
not finished until its result is observed. No hooks, observer, scheduler or worker
start during installation, metadata discovery or diagnosis. Written recipes in
MVP remain procedures, not an autonomous graph engine.

Do not create a second generic agent engine, evidence database, installer or quality
service for every extension. Specialized work uses selected bundles and the same
policy/source/state/evidence contracts. Domain-specific runtime dependencies remain
optional and separately admitted.
