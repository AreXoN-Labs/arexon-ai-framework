---
name: specialist-property-based-invariants
description: "Generate bounded cases from a domain invariant and retain minimal counterexamples."
license: MIT
---

# Property Based Invariants

## Activation
- Use when a behavior has meaningful algebraic, round-trip or state-transition properties.
- Do not use for generating arbitrary values without an independent correctness requirement.

## Procedure
1. State the invariant independently of the implementation, including its preconditions and allowed equivalence. Examples include preserving record membership through a transformation or rejecting an invalid state transition, not merely returning the same internal helper output twice.
2. Choose bounded generators for valid, invalid and boundary inputs. Respect task data scopes and avoid relying on external services; structure generation so rare cases such as duplicate keys or empty partitions are actually reachable.
3. When a property fails, retain the seed and minimized counterexample while checking that shrinking preserved the relevant preconditions. A tiny but out-of-domain example may no longer demonstrate the original defect.
4. Repair the owning behavior and add a readable regression for the discovered case. Report generated scope, limits and unsuccessful exploration honestly. Passing a finite search supports the tested invariant over those observations, not proof of every possible input or a replacement for required integration evidence.

## Acceptance
- Generated failures produce replayable minimal examples that still satisfy the stated preconditions.
- The property is independent of implementation details and preserves positive/negative domain coverage.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
