---
name: rule-cpp-narrowing-at-interface
description: "Check C++ narrowing where the public quantity changes representation."
license: MIT
---

# Check C++ narrowing where the public quantity changes representation.

## Activation

Apply when a conversion changes integer width, signedness or floating range. Exclude adding casts solely to silence diagnostics.

## Execution

Compare the source domain with the destination representation before converting. An explicit cast documents syntax, not safety. Preserve negative and oversized-input behavior at the owning boundary and avoid silently truncating lengths used for native calls or allocations.

## Verification

Test values immediately outside the accepted destination range and verify rejection or explicitly defined conversion behavior.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
