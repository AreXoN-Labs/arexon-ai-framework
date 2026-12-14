---
name: template-agent-work-order
description: "Define an independently owned delegated work item."
license: MIT
---

# Define an independently owned delegated work item.

## Activation

Use when authorized parallel work needs a precise contributor assignment. Exclude launching agents automatically or assigning competing writers the same surface. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- assignment: {goal, owned_files_or_responsibility, accepted_baseline, allowed_actions}.
- boundaries: {other_owners, input_artifacts, dependencies, excluded_scope, resource_constraints}.
- completion: {observable_acceptance, required_checks, returned_artifacts, unresolved_effects, review_owner}.

1. Give the worker enough source context to implement the assigned behavior without exposing unrelated private material. State that other contributors are active and their edits must be preserved.

2. Choose a deliverable whose integration can be checked independently and name the first prerequisite. Distinguish the assignment from platform authority; a written role cannot grant filesystem, provider or publication access. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- Ownership and acceptance are explicit before shared work begins.
- The worker can return concrete artifacts without expanding permissions or conflicting edits.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
