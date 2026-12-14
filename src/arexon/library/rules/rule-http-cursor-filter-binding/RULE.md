---
name: rule-http-cursor-filter-binding
description: "Bind a pagination cursor to the query semantics it continues."
license: MIT
---

# Bind a pagination cursor to the query semantics it continues.

## Activation

Apply when API cursors outlive one page request. Exclude assuming a live result set always provides snapshot completeness.

## Execution

Include relevant filters, order and version assumptions in cursor eligibility. Reject a cursor reused for another scope instead of restarting silently or returning a plausible unrelated page. Preserve stable tie-breakers for equal order values and explicit end-of-list signals.

## Verification

Reuse a cursor with changed filters and exercise equal-key records; invalid continuation must not appear as complete traversal.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
