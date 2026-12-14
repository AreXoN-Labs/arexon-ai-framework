-- Proposed C06 version append, parameter-bound; caller already admitted/validated.
-- Execute under BEGIN IMMEDIATE; conditional project generation/fence advance and
-- all required version-bound edges must succeed in this same transaction.
INSERT INTO records(project_id,record_id,record_type,schema_version,revision,body_json,body_digest)
SELECT :project_id,:record_id,:record_type,:schema_version,:revision,:body_json,:body_digest
WHERE :revision = :expected_revision + 1
AND :expected_revision = (SELECT COALESCE(MAX(revision),0) FROM records
 WHERE project_id=:project_id AND record_id=:record_id)
AND EXISTS (SELECT 1 FROM projects WHERE project_id=:project_id
 AND generation=:expected_generation AND fence=:expected_fence);
