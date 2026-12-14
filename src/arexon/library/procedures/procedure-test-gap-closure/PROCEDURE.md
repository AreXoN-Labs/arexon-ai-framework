---
name: procedure-test-gap-closure
description: "Close a concrete acceptance gap with a discriminating behavioral test."
license: MIT
---

# Close a concrete acceptance gap with a discriminating behavioral test.

## Activation

Use when a required behavior lacks observable regression coverage. Exclude raising a coverage percentage through assertions that mirror implementation. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Map the missing requirement to its public seam and the plausible defect that would violate it. Reuse an existing fixture or harness when it can observe the effect directly.

2. Construct the smallest input that distinguishes correct and incorrect behavior. Define the expected result from the contract or independent calculation, preserving meaningful empty, boundary and failure states.

3. Run the new case against the current behavior and repair the owning code only when that is within scope. A test that already passes can still close a coverage gap, but it does not prove a defect was fixed.

4. Execute the directly affected regression and record the precise criterion now covered. Keep unavailable installed or platform paths explicit and avoid replacing them with source-pattern checks labeled as integration tests.

## Acceptance

- The new case would detect a plausible violation of the named requirement.
- Coverage claims identify behavior rather than only line or test counts.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
