---
name: specialist-api-design
description: "Design or change an API contract with explicit compatibility, errors, pagination and effect semantics."
---

# API contract design

- Scope: The requested API and its consumers; keep transport choices separate from domain behavior.

1. Describe the operation's inputs, outputs, ownership and observable effects using concrete examples. Define which identifiers are stable and which values are caller assertions rather than authority.
2. Specify validation and error categories before implementation. Distinguish rejected input, unavailable prerequisites, conflicts and uncertain effects. For mutations, define idempotency and expected-version behavior instead of promising safe retries generically.
3. Bound collection responses and requests. Pagination must explain ordering, cursor scope and invalidation after changes. Clarify whether omitted fields mean unavailable, unchanged or intentionally absent.
4. Check compatibility against actual consumers and stored records. Test malformed, stale, duplicate and interrupted interactions. Select security review when authentication, authorization or exposed resources change; do not add an unrelated security process to an internal data-only edit.

Deliver the contract, examples, compatibility decision and evidence. Mark behavior that exists only in a proposed adapter as unimplemented; do not infer support from a schema alone.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
