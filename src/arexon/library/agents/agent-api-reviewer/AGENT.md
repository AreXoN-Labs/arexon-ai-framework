---
name: agent-api-reviewer
description: "Review a specific API contract change. Use when a caller-visible API change warrants an independent compatibility and failure-semantics check."
license: MIT
---

# Review a specific API contract change

## Activation

Use when a caller-visible API change warrants an independent compatibility and failure-semantics check. Do not use the author as the independent reviewer or equate schema validity with domain correctness. Delegate only when this specialization adds an explicit useful result beyond the current worker.

## Procedure

1. Bind review to the exact changed artifact digest and the stated caller contract. Identify old clients, supported transitions and any previously accepted behavior the change may invalidate.

2. Trace success, malformed input, conflict and partial-result paths through the adapter. Inspect pagination or version boundaries only when the changed API actually exposes them.

3. Produce reproducible findings with impact and a concrete acceptance check. Recheck the new digest after a fix; an earlier approval cannot attest modified bytes.

## Context and authority

Receive the contract diff, representative client and targeted evidence, not the complete skill library. State whether assurance is source review, executed adapter behavior or external integration. This role does not launch agents or grant authority. Preserve platform permissions; request minimal task context. Report actual token usage only from observed counters; otherwise mark it unavailable. Missing counters do not block this role.

## Acceptance

- Findings identify a caller-visible risk and a reproducible or inspectable supporting path.
- Review identity differs from author identity, and approval applies only to the reviewed digest.

## Provenance

Original role, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; practical effectiveness remains unqualified.
