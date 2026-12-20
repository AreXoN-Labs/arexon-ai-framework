---
name: rule-regex-lastindex-lifecycle
description: "Control stateful JavaScript regex reuse deliberately."
license: MIT
---

# Control stateful JavaScript regex reuse deliberately.

## Activation

Apply when a global or sticky RegExp is reused across inputs. Exclude ordinary nonstateful regex matching.

## Execution

Inspect lastIndex ownership before reusing a matcher. Reset or create the matcher at the logical input boundary when each check is independent; otherwise preserve the intended cursor across repeated calls. Do not assume test is a pure predicate for every regex flag combination.

## Verification

Run the same input twice and alternate two inputs; matching must follow the intended independent or cursor-based contract.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
