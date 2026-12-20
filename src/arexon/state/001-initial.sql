-- Normative proposed project-store schema v1; not a shipped migration runner.
-- Caller owns BEGIN IMMEDIATE/COMMIT, application_id/user_version and digest ledger.
CREATE TABLE schema_migrations (
    version INTEGER PRIMARY KEY CHECK(version >= 1),
    previous_version INTEGER NOT NULL CHECK(previous_version >= 0),
    migration_digest TEXT NOT NULL CHECK(length(migration_digest)=71 AND substr(migration_digest,1,7)='sha256:' AND substr(migration_digest,8) NOT GLOB '*[^0-9a-f]*'),
    applied_at TEXT NOT NULL
) STRICT;
CREATE TABLE projects (
    project_id TEXT PRIMARY KEY CHECK(length(project_id)=36 AND substr(project_id,1,4)='prj-' AND substr(project_id,5) NOT GLOB '*[^0-9a-f]*'),
    singleton INTEGER NOT NULL UNIQUE CHECK(singleton=1),
    instance_id TEXT NOT NULL,
    root_binding_digest TEXT NOT NULL CHECK(length(root_binding_digest)=71 AND substr(root_binding_digest,1,7)='sha256:' AND substr(root_binding_digest,8) NOT GLOB '*[^0-9a-f]*'),
    generation INTEGER NOT NULL DEFAULT 0 CHECK(generation BETWEEN 0 AND 9007199254740991),
    fence INTEGER NOT NULL DEFAULT 1 CHECK(fence BETWEEN 1 AND 9007199254740991)
) STRICT;
CREATE TABLE records (
    project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE RESTRICT,
    record_id TEXT NOT NULL,
    record_type TEXT NOT NULL CHECK(record_type IN ('Project','Session','Task','Instruction','Source','Artifact','Skill','Agent','Extension','Permission','Workflow','Checkpoint','Evidence','TestResult','TokenMeasurement','AuditEvent','OperationEnvelope','ContextPlan','BudgetReservation','CacheEntry','VerificationResult','AdapterCapabilities','InstallReceipt','DecisionRecord')),
    schema_version TEXT NOT NULL CHECK(schema_version='1.0'),
    revision INTEGER NOT NULL CHECK(revision BETWEEN 1 AND 9007199254740991),
    body_json TEXT NOT NULL CHECK(length(CAST(body_json AS BLOB)) <= 1048576 AND json_valid(body_json)=1),
    body_digest TEXT NOT NULL CHECK(length(body_digest)=71 AND substr(body_digest,1,7)='sha256:' AND substr(body_digest,8) NOT GLOB '*[^0-9a-f]*'),
    PRIMARY KEY(project_id,record_id,revision),
    CHECK(COALESCE(json_type(body_json,'$.project_id'),'')='text' AND json_extract(body_json,'$.project_id') IS project_id),
    CHECK(COALESCE(json_type(body_json,'$.record_id'),'')='text' AND json_extract(body_json,'$.record_id') IS record_id),
    CHECK(COALESCE(json_type(body_json,'$.record_type'),'')='text' AND json_extract(body_json,'$.record_type') IS record_type),
    CHECK(COALESCE(json_type(body_json,'$.schema_version'),'')='text' AND json_extract(body_json,'$.schema_version') IS schema_version),
    CHECK(COALESCE(json_type(body_json,'$.revision'),'')='integer' AND json_extract(body_json,'$.revision') IS revision)
) STRICT;
CREATE TABLE record_edges (
    project_id TEXT NOT NULL,
    from_id TEXT NOT NULL,
    from_revision INTEGER NOT NULL,
    to_id TEXT NOT NULL,
    to_revision INTEGER NOT NULL,
    relation TEXT NOT NULL CHECK(relation IN ('DERIVED_FROM','REQUIRES','OBSERVES','REVIEWS','INVALIDATES','ARTIFACT_REF','RETENTION_REF')),
    PRIMARY KEY(project_id,from_id,from_revision,to_id,to_revision,relation),
    FOREIGN KEY(project_id,from_id,from_revision) REFERENCES records(project_id,record_id,revision) ON DELETE RESTRICT,
    FOREIGN KEY(project_id,to_id,to_revision) REFERENCES records(project_id,record_id,revision) ON DELETE RESTRICT
) STRICT;
CREATE TABLE operations (
    project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE RESTRICT,
    operation_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL CHECK(length(idempotency_key) BETWEEN 1 AND 128),
    action_digest TEXT NOT NULL CHECK(length(action_digest)=71 AND substr(action_digest,1,7)='sha256:' AND substr(action_digest,8) NOT GLOB '*[^0-9a-f]*'),
    expected_generation INTEGER NOT NULL CHECK(expected_generation BETWEEN 0 AND 9007199254740991),
    owner_fence INTEGER NOT NULL CHECK(owner_fence BETWEEN 1 AND 9007199254740991),
    state TEXT NOT NULL CHECK(state IN ('INTENT','OBSERVED','CONFIRMED','FAILED','UNKNOWN','CANCELLED')),
    result_record_id TEXT,
    result_revision INTEGER,
    CHECK((result_record_id IS NULL) = (result_revision IS NULL)),
    PRIMARY KEY(project_id,operation_id),
    UNIQUE(project_id,idempotency_key),
    FOREIGN KEY(project_id,result_record_id,result_revision) REFERENCES records(project_id,record_id,revision) ON DELETE RESTRICT
) STRICT;
CREATE TABLE artifact_objects (
    project_id TEXT NOT NULL REFERENCES projects(project_id) ON DELETE RESTRICT,
    digest TEXT NOT NULL CHECK(length(digest)=71 AND substr(digest,1,7)='sha256:' AND substr(digest,8) NOT GLOB '*[^0-9a-f]*'),
    byte_length INTEGER NOT NULL CHECK(byte_length BETWEEN 0 AND 268435456),
    publication_state TEXT NOT NULL CHECK(publication_state IN ('TEMPORARY','PUBLISHED','MISSING','CORRUPT')),
    PRIMARY KEY(project_id,digest)
) STRICT;
CREATE TABLE artifact_leases (
    project_id TEXT NOT NULL,
    artifact_digest TEXT NOT NULL,
    holder_operation_id TEXT NOT NULL,
    fence INTEGER NOT NULL CHECK(fence BETWEEN 1 AND 9007199254740991),
    expires_at TEXT NOT NULL,
    PRIMARY KEY(project_id,artifact_digest,holder_operation_id),
    FOREIGN KEY(project_id,artifact_digest) REFERENCES artifact_objects(project_id,digest) ON DELETE RESTRICT,
    FOREIGN KEY(project_id,holder_operation_id) REFERENCES operations(project_id,operation_id) ON DELETE RESTRICT
) STRICT;
CREATE TABLE generations (
    project_id TEXT NOT NULL,
    generation INTEGER NOT NULL CHECK(generation BETWEEN 1 AND 9007199254740991),
    checkpoint_record_id TEXT NOT NULL,
    checkpoint_revision INTEGER NOT NULL,
    owner_fence INTEGER NOT NULL CHECK(owner_fence BETWEEN 1 AND 9007199254740991),
    source_set_digest TEXT NOT NULL CHECK(length(source_set_digest)=71 AND substr(source_set_digest,1,7)='sha256:' AND substr(source_set_digest,8) NOT GLOB '*[^0-9a-f]*'),
    state TEXT NOT NULL CHECK(state IN ('PREPARED','COMPLETE','INVALID')),
    PRIMARY KEY(project_id,generation),
    FOREIGN KEY(project_id,checkpoint_record_id,checkpoint_revision) REFERENCES records(project_id,record_id,revision) ON DELETE RESTRICT
) STRICT;
CREATE TABLE eligibility (
    project_id TEXT NOT NULL,
    record_id TEXT NOT NULL,
    checked_revision INTEGER NOT NULL CHECK(checked_revision BETWEEN 1 AND 9007199254740991),
    checked_epoch TEXT NOT NULL,
    source_set_digest TEXT,
    status TEXT NOT NULL CHECK(status IN ('UNVERIFIED','CURRENT','STALE','REVOKED')),
    PRIMARY KEY(project_id,record_id),
    FOREIGN KEY(project_id,record_id,checked_revision) REFERENCES records(project_id,record_id,revision) ON DELETE RESTRICT
) STRICT;
CREATE INDEX records_type ON records(project_id,record_type,record_id);
CREATE INDEX edges_reverse ON record_edges(project_id,to_id,relation);
CREATE INDEX operations_state ON operations(project_id,state,operation_id);

-- Current logical head is a view; historical bodies and edges remain version-bound.
CREATE VIEW record_heads AS
SELECT r.* FROM records r WHERE NOT EXISTS (
 SELECT 1 FROM records newer WHERE newer.project_id=r.project_id
 AND newer.record_id=r.record_id AND newer.revision>r.revision
);
