---
name: template-context-budget-ledger
description: "Record context preparation budgets without inventing token usage."
license: MIT
---

# Record context preparation budgets without inventing token usage.

## Activation

Use when a task needs accountable selection and context-size decisions. Exclude maximizing byte reduction at the expense of mandatory information. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- scope: {task_identity, catalog_identity, mandatory_items, selected_items, dependencies}.
- budget: {context_byte_limit, optional_item_priority, memory_limit_if_defined, actual_provider_limits}.
- observations: {catalog_bytes, instruction_bytes, envelope_bytes, preparation_time, native_tokens, rejected_requirements}.

1. Separate available library metadata from delivered original instruction bytes. Preserve mandatory instructions and dependencies first, and document controlled expansion when a requirement is uncertain rather than silently dropping it.

2. Record actual measured quantities in their own units and retain missing native counters as unknown. Compare the total context and selection overhead with the same task boundary when evaluating a cache or reduction proposal. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The ledger accounts for required context and any deliberate exclusions.
- Bytes, estimates and observed native counters cannot be merged into a false saving.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
