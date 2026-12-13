# State, SQLite and recovery specification

C06 owns per-project state. [001-initial.sql](sql/001-initial.sql) defines nine STRICT
tables: schema_migrations, projects, records, record_edges, operations, artifact_objects,
artifact_leases, generations and eligibility. SQL is a proposed contract artifact,
not a shipped migration/recovery runner. Only owned synthetic fixtures were tested.

## Open and transaction contract

Default state lives in an explicitly admitted local per-user project namespace,
separate from untrusted source content and public Git. Project identity is logical;
a local instance/root binding and current process admission epoch prevent treating
restored/copied observations as live capabilities. No automatic global project scan.
Reject foreign/unadmitted DB files; arbitrary SQLite imports are unsupported. Doctor
may report unavailable/foreign state without opening it or creating an empty store.
Only qualified owned stores are opened; read-only URI is built from a safe canonical
path with mode=ro, never a caller-controlled URI/query or immutable=1 on live state.

For new owned/writer connections, explicitly require journal_mode=DELETE,
synchronous=FULL, foreign_keys=ON, trusted_schema=OFF and extension loading disabled;
verify actual readback/capabilities. V1 refuses unexpected WAL/foreign/newer schema
for writes instead of changing it. Read-only diagnosis never sets persistent PRAGMAs,
migrates or initializes. Validate exact SQLite source/build/options and JSON/STRICT/
backup capabilities. Limit SQL length/data and ATTACH capability; no SQL expression,
identifier, PRAGMA or migration comes from task/config/extension content.

Python>=3.12 connection uses explicit transaction mode (`autocommit=True`, SQL
BEGIN IMMEDIATE/COMMIT/ROLLBACK). Connection.commit() is not used as a substitute
for an explicit SQL COMMIT in that mode. New-schema migration runs admitted static
DDL and the migration digest/version ledger in the same transaction. application_id
is 0x4152584e; user_version is 1. Unknown newer versions remain read-only/unsupported.
No CREATE IF NOT EXISTS masking a foreign/partial schema. Migration failure rolls
back all DDL/ledger changes; preserve verified pre-migration DB plus owned artifacts.

CAS inserts include expected previous record revision, project generation and owner fence;
exactly one inserted revision and conditional project-generation update is success. Busy acquisition is bounded to 2000ms and returns
CONFLICT, not infinite retry. No lock is held for a model/human/network wait. Duplicate
idempotency key with identical current action scope returns the prior observation;
different payload or UNKNOWN effect blocks/requires reconciliation. Do not hide a
conflict with INSERT OR IGNORE. STRICT does not replace strict JSON/domain checks.
records validates repeated body headers and project FKs; required reference edges
are written with the record. SQL cannot independently prove artifact hashes or truth.

## Freshness, decisions and project isolation

Persist only admitted typed records under the correct project; global app/runtime
receipts are separate owned JSON, not null-project rows in a project DB. Histories
and DecisionRecords retain original identities. Every current eligibility check is
bound to checked_revision, source set and the current trusted validation epoch;
stored CURRENT/PASS is historical data until revalidated. Restoring/restarting never
rehydrates process-local grants, approvals or independent identity from JSON/DB.
C02 re-admits current scope; C07 rechecks affected evidence, keeping valid unchanged
work without model-driven repetition. Invalidation traverses dependency/derived
edges, records reason and preserves historical observations.

## Checkpoints and effects

Before publication, reserve operation/generation/fence in a short transaction.
Write/synchronize owned temp artifacts; hash the actual bytes; atomically rename
within the same qualified filesystem and synchronize metadata where supported.
Revalidate sources/config/fence/final objects, then commit the COMPLETE generation
reference. SQLite does not atomically commit files/services. Crash before DB reference
leaves an ineligible temp/orphan; missing/corrupt committed object invalidates resume.
Reject stale writers after lease expiry using version/fence, not a lease alone.

`resume inspect` compares schema/runtime/client/source/config/package/grant identities,
complete artifact manifest, current evidence and external effect states. Changed
inputs invalidate only affected scope. UNKNOWN acknowledgment requires an external
operation-ID query/idempotency/reconciliation where supported; otherwise stop. Never
replay blindly or claim database rollback undoes a completed external action. Full
checkpoint creation/replay remains future qualified implementation, not MVP support.

## Backup, restore and rollback

V1 backup uses an explicit bounded maintenance window: refuse in-flight artifact
publication/deletion; acquire the project writer/GC exclusion and reserve all referenced
objects. Keep writes/GC blocked while a separate admitted read-only connection's
SQLite backup API copies a consistent DB to a new target and referenced artifacts
are copied/hashed. Never backup a live DB with plain cp or omit sidecars. No existing
destination is overwritten. Cancellation/error leaves an unaccepted temp, not a backup.
Validate backup completion, integrity_check, foreign_key_check, schema/migration and
all semantic record/object manifests before acceptance. Release leases after failure
or successful accepted backup; impose an operation deadline rather than a permanent
lock. Large/online backup optimization is later work requiring its own protocol.

Restore first into a new isolated unregistered namespace. Check the same identities,
artifacts, current consent and schema compatibility. Logical project IDs/history may
be preserved for audit, but current instance/admission epoch and grant eligibility
are not replayed; active registration/retargeting needs a separate explicit plan.
No automatic activation of restored reviews, evidence or secrets. An application
binary rollback does not downgrade schemas or reverse external effects. Before a
migration, retain a verified closed/backup-API snapshot and owned artifact manifest;
rollback must pass restore validation, not just match a file digest.

Retention/deletion covers raw/derived data, journals, snapshots, backups and exports.
Tombstones revoke current payload-dependent claims. SQLite row deletion/VACUUM or a
hash chain cannot promise forensic erasure or deletion of external copies. Avoid
raw secret retention; exact content storage needs its own grant. Power-loss/filesystem/
concurrent native behavior and product recovery tests remain NOT_RUN.

## Immutable revision storage (normative refinement)

records is append-only with key **(project_id, record_id, revision)**. Every old body
and its canonical digest remain addressable until a separately authorized retention
purge. record_heads is a read-only latest-revision view, not a second mutable store.
Never UPDATE an old Source/TestResult/Evidence/Task body. Under BEGIN IMMEDIATE,
check expected project generation/fence and current MAX(revision) for that ID, then
INSERT the next revision and its exact-version edges; advance project generation
with a conditional update and commit together. Zero affected rows is CONFLICT; the
whole transaction rolls back. Initial insert requires no prior ID. A unique constraint
prevents duplicate revisions. SQL CAS does not replace domain/trust checks.

record_edges stores both from_revision and to_revision and FKs to the corresponding
immutable rows. Operation results, generation checkpoints and eligibility similarly
bind exact revisions. IDs in record bodies are compact references: their authoritative
resolution for an observation is its committed version-bound edge set, never today's
record_heads. All required edges must exist in the same commit; missing/wrong-project/
wrong-version references reject. New revision invalidates affected current eligibility
but does not alter historical evidence/edges. Replay/gates must validate old source
identities against the current admitted scope before reuse. An original historical
PASS is retained as historical, not reinterpreted against a new payload.

Retention purges are future explicit maintenance operations requiring current rights,
complete dependent-claim invalidation and a deletion plan covering DB/object/backup
copies. Do not silently drop history to save space or claim forensic erasure.

The original [append-record.sql](sql/append-record.sql) is the exact proposed parameter-bound CAS statement. Caller validates the strict record and compares rowcount=1 before conditional project-generation advance/edges/commit; any failure rolls back the transaction. It is not a shipped repository service.
