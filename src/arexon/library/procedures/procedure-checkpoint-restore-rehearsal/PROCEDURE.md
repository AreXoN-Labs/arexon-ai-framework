---
name: procedure-checkpoint-restore-rehearsal
description: "Rehearse project-state recovery into a separate owned destination."
license: MIT
---

# Rehearse project-state recovery into a separate owned destination.

## Activation

Use explicitly when a local project requires a verified metadata checkpoint and recovery exercise. Do not use for overwriting live state or treating restored metadata as restored external effects. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Use ProjectRecovery from src/arexon/cli/recovery.py for the intended project and owned state namespace. Confirm the actual runtime and state adapter are qualified for this local operation.

2. Create a checkpoint in an absent owned destination and keep its returned manifest. Verify the snapshot through verify_snapshot before attempting recovery, checking project and source identity rather than trusting a convenient filename.

3. Restore through restore_snapshot into a separate absent destination. Keep the newly returned project origin and unregistered activation state explicit; no persisted receipt or backup data restores live grants.

4. Inspect the restored metadata and compare the required records with the checkpoint. Preserve the original live state and report external effects as unreconciled until a separate qualified process checks them.

## Acceptance

- Snapshot verification and separate-destination metadata recovery are observed.
- Live state and authority are not overwritten or reconstructed from the backup.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
