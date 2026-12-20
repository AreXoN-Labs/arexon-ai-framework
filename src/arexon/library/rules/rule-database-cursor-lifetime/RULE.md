---
name: rule-database-cursor-lifetime
description: "Close database cursors at the actual result-consumption boundary."
license: MIT
---

# Close database cursors at the actual result-consumption boundary.

## Activation

Apply when a reader retains cursors or lazy rows after transaction scope. Exclude closing a caller-owned connection as cursor cleanup.

## Execution

Determine whether rows are fully detached or still depend on a live cursor and transaction. Release owned cursor state after exhaustion, early stop and failure; do not assume obtaining an iterator means the database work completed. Preserve transaction visibility and connection reuse requirements.

## Verification

Stop a lazy result early and check the owned cursor and connection return to their documented usable state.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
