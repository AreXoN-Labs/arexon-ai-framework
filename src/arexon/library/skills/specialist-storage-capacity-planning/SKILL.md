---
name: specialist-storage-capacity-planning
description: "Plan peak storage for a scoped operation with owned retention and rollback artifacts."
license: MIT
---

# Storage Capacity Planning

## Activation
- Use when a build, migration or dataset operation may exceed available disk space.
- Do not use for deleting unrelated files or imposing an arbitrary global free-space percentage.

## Procedure
1. Measure available space at the intended filesystem and inventory the operation's actual owned inputs, outputs and intermediates. Distinguish logical bytes, filesystem allocation and shared or compressed content when those affect the estimate.
2. Estimate the peak overlap of original data, staging, journals and required rollback copies. Use observed artifact sizes where available and expose uncertain growth rather than counting only the final output.
3. Choose an incremental or reuse strategy that preserves correctness and recovery. Avoid unnecessary full repository or environment copies, but do not delete the only known working reference merely to fit a temporary peak.
4. Define retention ownership and a completion-based cleanup plan for generated artifacts. Re-measure after the operation and reconcile the difference. Insufficient capacity blocks the dependent write, not unrelated preparation; removing another project's files requires separate authority and is not an implicit remedy.

## Acceptance
- Peak estimates include temporary overlap and required recovery artifacts on the correct filesystem.
- Before/after observations reconcile owned artifacts without unauthorized deletion or fabricated free-space values.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
