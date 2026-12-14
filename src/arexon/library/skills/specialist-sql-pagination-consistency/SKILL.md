---
name: specialist-sql-pagination-consistency
description: "Design SQL pagination that preserves ordering and cursor scope under concurrent changes."
license: MIT
---

# Sql Pagination Consistency

## Activation
- Use when a query returns multiple pages over mutable data.
- Do not use for sorting one complete immutable result entirely in memory.

## Procedure
1. Define a total stable order, including a tie breaker, and the population the cursor represents. Explain whether pages use a consistent snapshot or deliberately reflect a changing dataset.
2. Compare offset and key-based traversal against the actual query, indexes and update behavior. A faster cursor is not correct if updates can move records across its boundary unnoticed.
3. Build fixtures with equal sort values, insertions, deletions and updates between page requests. Bind a cursor to relevant filters, order and scope so it cannot be reused for a different query or project.
4. Verify that the supported consistency model has no unexplained duplicates or omissions. Return an explicit stale/unsupported result when the promised snapshot cannot be maintained. Keep authorization checks independent of cursor syntax; possession of a valid-looking token is not permission to read another population.

## Acceptance
- Concurrent boundary fixtures match the declared snapshot or live-traversal semantics.
- Cursor reuse with changed filters, order or resource scope is rejected or explicitly invalidated.

## Provenance
Record schema/provider versions, source snapshots and actual transaction or restore evidence. Unexecuted concurrency and recovery paths remain UNKNOWN; design references are related inventory metadata rather than copied procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
