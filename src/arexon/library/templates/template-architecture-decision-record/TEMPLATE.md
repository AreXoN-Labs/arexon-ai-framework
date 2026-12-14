---
name: template-architecture-decision-record
description: "Record an architecture decision with alternatives and reversal triggers."
license: MIT
---

# Record an architecture decision with alternatives and reversal triggers.

## Activation

Use when a consequential architecture choice needs a durable rationale. Exclude producing a large design document for a trivial delegated implementation choice. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- decision: {question, owner, scope, current_constraints, decision_date}.
- alternatives: [{name, supported_benefits, costs, evidence, rejected_reason}].
- consequences: {selected_option, compatibility, migration_steps, unresolved_assumptions, reversal_trigger}.

1. State the observable problem before naming the chosen technology. Include the simplest viable alternative and the actual evidence that discriminates it from the recommendation.

2. Link the bounded experiment or caller example supporting the choice. Separate an accepted decision from proposed implementation and future platform qualification. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The rationale connects a real constraint to a supported choice.
- A future contributor can identify when the decision should be reconsidered.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
