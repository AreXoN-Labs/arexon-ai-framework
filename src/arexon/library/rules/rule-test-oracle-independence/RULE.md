---
name: rule-test-oracle-independence
description: "Check observable behavior against an independent expectation."
license: MIT
---

# Check observable behavior against an independent expectation.

## Activation

Apply when a regression or acceptance test is being designed. Do not apply to requiring a separate implementation for every trivial assertion. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the user-visible invariant or failure the test must distinguish. Choose an expected result from the contract, a hand-computable example or a genuinely independent reference rather than copying the implementation's intermediate calculation.

2. Include a counterexample that a plausible wrong implementation would fail. For permission, retry or recovery behavior, observe the effect or preserved state rather than only the returned label.

3. Keep fixtures small enough to diagnose and cover meaningful boundaries. Repeating the same generated formula in both the implementation and expected output can allow the same defect to pass twice.

4. Verify that the test fails under the targeted incorrect behavior when practical. Record unavailable integration scope separately instead of substituting a source-pattern assertion for actual runtime correctness.

## Acceptance

- The test distinguishes the intended behavior from a plausible defect.
- Expected outcomes are grounded independently of the code path under test.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
