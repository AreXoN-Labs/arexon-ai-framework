# Core record and port contracts

The schemas define exact required fields/types/ranges/nullability; common header:
record_type, schema_version=1.0, typed record_id, project_id (nullable only for global
operation/audit/install records), revision>=1 and created_at. IDs and serialized
trust/freshness/status are data. Only an authenticated, role-bound core operation
can produce current eligibility or a process-local grant; imported records cannot.

Version/error/canonicalization rules are in [data schemas](data-schemas.md).
[port-contracts.csv](port-contracts.csv) gives every P01–P22 exact authorization,
effects/commit/retry/deadline/cancel contract, using closed schemas rather than open
payload bags. The public CLI is not a raw repository writer or arbitrary port server.



| Record contract | Owner / purpose | Error and acceptance boundary |
| --- | --- | --- |
| [Project](schemas/contracts.schema.json#/$defs/Project) | C01: Bind logical identity without making locator data a grant | INVALID_INPUT;DENIED;CONFLICT: Distinct project roots/state cannot read or mutate each other; registration drift is explicit |
| [Session](schemas/contracts.schema.json#/$defs/Session) | C06: Separate session history from execution recovery | INVALID_INPUT;UNSUPPORTED;DRIFT: Restore only declared compatible state; metadata history never implies effect replay |
| [Task](schemas/contracts.schema.json#/$defs/Task) | C05: A task declaration cannot self-prove completion | INVALID_INPUT;DENIED;CONFLICT;INCOMPLETE: No VERIFIED transition without a fresh qualified gate over exact acceptance/source scope |
| [Instruction](schemas/contracts.schema.json#/$defs/Instruction) | C03: Separate program read, emitted pages, model delivery and application | INVALID_INPUT;DRIFT;INCOMPLETE;UNSUPPORTED: Missing/changed/out-of-order required pages or unknown effective native scope prevent completeness |
| [Source](schemas/contracts.schema.json#/$defs/Source) | C03: Retain exact source identity and provenance | INVALID_INPUT;DENIED;DRIFT: Digest uses the same opened bytes actually read; source/config changes invalidate dependent current evidence |
| [Artifact](schemas/contracts.schema.json#/$defs/Artifact) | C06: Track owned outputs without implying global rollback | INVALID_INPUT;DENIED;DRIFT;INCOMPLETE: A missing/corrupt or wrong-digest artifact cannot qualify a generation or verification |
| [Skill](schemas/contracts.schema.json#/$defs/Skill) | C04: Select guidance without loading all bodies or granting tools | INVALID_INPUT;DENIED;CONFLICT;UNSUPPORTED: Metadata-only discovery never activates resources or imports package code |
| [Agent](schemas/contracts.schema.json#/$defs/Agent) | C04: Distinguish role selection from agent process creation | INVALID_INPUT;DENIED;UNSUPPORTED: Agent metadata cannot spawn a process, gain authority or claim independent review |
| [Extension](schemas/contracts.schema.json#/$defs/Extension) | C04: Version and admit public/private bundles independently of installation | INVALID_INPUT;DENIED;CONFLICT;UNSUPPORTED: Unknown rights/dependencies/grants or executable resources prevent activation; visibility does not grant trust |
| [Permission](schemas/contracts.schema.json#/$defs/Permission) | C02: Represent requests/observations without serializing an execution grant | INVALID_INPUT;DENIED;DRIFT: Imported Permission JSON never creates a trusted process-local capability; exact current scope is re-evaluated |
| [Workflow](schemas/contracts.schema.json#/$defs/Workflow) | C05: Keep original procedures distinct from a graph executor | INVALID_INPUT;CONFLICT;DENIED;UNSUPPORTED: Reject cycles and undeclared operations; MVP recipes do not automatically execute |
| [Checkpoint](schemas/contracts.schema.json#/$defs/Checkpoint) | C06: A checkpoint describes exactly what can be recovered | INVALID_INPUT;CONFLICT;DRIFT;INCOMPLETE: Only complete matching generations and known effect scope may resume; unknown effects block replay |
| [Evidence](schemas/contracts.schema.json#/$defs/Evidence) | C07: Link requirements to observations without authenticating a claim by hash alone | INVALID_INPUT;DRIFT;INCOMPLETE;DENIED: Unsupported imported claims remain unqualified; gate uses independently admitted observations |
| [TestResult](schemas/contracts.schema.json#/$defs/TestResult) | C07: A test-source record is not a passing execution | INVALID_INPUT;DRIFT;INCOMPLETE: PASS requires actual scoped runner evidence; NOT_RUN cannot be inferred as zero failures |
| [TokenMeasurement](schemas/contracts.schema.json#/$defs/TokenMeasurement) | C07: Separate measured, estimated, unavailable and subset counters | INVALID_INPUT;INCOMPLETE;UNSUPPORTED: Unavailable counters/cost are null; subset/cumulative/retry/child totals must not be double-counted |
| [AuditEvent](schemas/contracts.schema.json#/$defs/AuditEvent) | C07: Record minimal ordered audit transitions with deletion duties | INVALID_INPUT;DENIED;DRIFT: No raw secret retained for immutable-history convenience; deletion invalidates payload-dependent current claims |
| [OperationEnvelope](schemas/contracts.schema.json#/$defs/OperationEnvelope) | C01: Human/JSON/JSONL output share status, scope and errors | INVALID_INPUT;UNSUPPORTED: Exit zero qualifies only the named completed operation, not all project/product requirements |
| [ContextPlan](schemas/contracts.schema.json#/$defs/ContextPlan) | C03: Make optional context selection distinct from required instruction acquisition | INVALID_INPUT;DRIFT;INCOMPLETE;DENIED: Budget exhaustion cannot silently drop required content or weaken gates |
| [BudgetReservation](schemas/contracts.schema.json#/$defs/BudgetReservation) | C05: Reserve required work before optional retries/children | INVALID_INPUT;DENIED;INCOMPLETE: A hard monetary cap cannot be promised with unknown telemetry or prices |
| [CacheEntry](schemas/contracts.schema.json#/$defs/CacheEntry) | C03: Cache reuse retains source/rights/permission freshness | INVALID_INPUT;DRIFT;DENIED: A cache hit is not a grant or evidence of active native context retention |
| [VerificationResult](schemas/contracts.schema.json#/$defs/VerificationResult) | C07: Distinct actors and exact reviewed scope, not author self-approval | INVALID_INPUT;DRIFT;INCOMPLETE;DENIED: Self-declared reviewer fields cannot authenticate independence or override missing mandatory evidence |
| [AdapterCapabilities](schemas/contracts.schema.json#/$defs/AdapterCapabilities) | C08: Negotiate client capabilities without importing host trust | INVALID_INPUT;UNSUPPORTED;DENIED;INCOMPLETE: Unknown startup/config/ambient executables block supervised native launch, not offline handoff |
| [InstallReceipt](schemas/contracts.schema.json#/$defs/InstallReceipt) | C09: Owned lifecycle receipts do not make a wheel or runtime trusted by themselves | INVALID_INPUT;DENIED;DRIFT;CONFLICT: Preserve unrelated files and block unknown bootstrap/runtime identities before project reads |
| [DecisionRecord](schemas/contracts.schema.json#/$defs/DecisionRecord) | C05: Preserve decision history without making old acceptance current authority | INVALID_INPUT;DRIFT;DENIED: Changed source/permission/config scope requires renewed applicability; historical decisions remain identifiable |

## Current-state authority and references

C02's trusted capability is an internal nonserializable object bound to actual
actor, project/instance, action/resource, source/config/policy digests and operation
lifetime. No Permission JSON, old approval/DecisionRecord or restored DB can recreate
it. Each use rechecks current constraints and ownership. Secret values never belong
in these records: resource IDs for secret use are opaque qualified broker references.

C06 inserts validated records and their required reference edges together. All
project-bound references resolve inside the same project; copying knowledge across
projects requires an explicit new admitted source/provenance record, never a hidden
cross-project FK. An exact same ID/revision/body may return the prior observation;
different payload or expected revision conflicts. Artifact identity does not prove
its content or external effects satisfy a task. Derived state/freshness requires
current admitted evidence, not just a stored string.

C07 admits deterministic runner, local-operator-attested, adapter-observed and future
cryptographic identity evidence with explicit limits. Self-declared author/reviewer
names cannot qualify independent review. MVP can retain a real operator's scoped
review of an AI-authored artifact; opaque native provenance stays unqualified.
Only a fresh scoped gate can move a task to VERIFIED, and only for its actual
mandatory criteria. Histories remain identifiable when current eligibility expires.
