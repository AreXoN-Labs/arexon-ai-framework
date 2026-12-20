---
name: rule-database-snapshot-meaning
description: "State which database snapshot a multi-read result represents."
license: MIT
---

# State which database snapshot a multi-read result represents.

## Activation

Apply when one operation reads related values in separate queries. Exclude assuming a transaction automatically gives one universal isolation level.

## Execution

Inspect the actual engine and isolation contract. Keep logically related reads within the supported observation boundary or report that they can see intervening writes. Do not label several independent successful queries as a coherent snapshot without evidence. Preserve concurrency requirements independently of result formatting.

## Verification

Use a controlled writer between reads and verify the promised consistency model rather than relying on a quiet database.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
