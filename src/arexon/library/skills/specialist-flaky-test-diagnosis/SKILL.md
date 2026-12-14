---
name: specialist-flaky-test-diagnosis
description: "Diagnose intermittent test failures without hiding them behind retries or broad timeouts."
license: MIT
---

# Flaky Test Diagnosis

## Activation
- Use when a reproducible or observed intermittent test failure lacks a stable cause.
- Do not use for rerunning already reliable tests solely to produce another green report.

## Procedure
1. Preserve the failing seed, order, environment and diagnostic artifact before rerunning. Separate an actual product race from test isolation, scheduling, randomness, external dependency and clock assumptions.
2. Choose controlled repetitions that distinguish those explanations, varying one material factor at a time. Record failures and attempts rather than reporting only the last successful run or an opaque retry count.
3. Inspect resource ownership and synchronization around the first inconsistent observation. Replace arbitrary sleeps with an observable condition where appropriate, and identify leaked global state or shared fixture identifiers.
4. Add a focused regression or deterministic failure fixture for the discovered cause. Verify neighboring behavior without weakening the assertion or extending all timeouts blindly. If the cause remains unknown, report the failure rate's observed scope and the next discriminating check; quarantine is a visible temporary decision, not a passing correctness result.

## Acceptance
- The investigation retains the original failing evidence and a tested causal explanation or explicit uncertainty.
- A repair stabilizes the targeted condition without deleting required assertions or concealing failed attempts.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
