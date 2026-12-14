---
name: rule-agent-file-ownership-contract
description: "Give parallel workers disjoint explicit write ownership."
license: MIT
---

# Give parallel workers disjoint explicit write ownership.

## Activation

Apply when more than one authorized agent edits a shared project. Exclude launching agents for one inseparable tiny change.

## Execution

Partition work by concrete file or module responsibility and state integration dependencies before dispatch. Preserve edits by other workers and reconcile changed shared assumptions before merging results. A task label alone does not establish that its implementation cannot conflict with another writer.

## Verification

Compare returned changed-file sets against assignments and inspect any overlapping surface before integration; do not revert another worker to restore a private baseline.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
