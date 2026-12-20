---
name: procedure-flaky-test-isolation
description: "Isolate a flaky test mechanism without normalizing away failures."
license: MIT
---

# Isolate a flaky test mechanism without normalizing away failures.

## Activation

Use when the same test alternates outcomes under apparently unchanged conditions. Exclude repeating tests until one passes or weakening the expected behavior. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Retain a failing observation with test order, seed, environment and shared-state clues. Separate genuine product nondeterminism from a test that assumes uncontrolled timing.

2. Choose one discriminating experiment, such as reversed order, isolated state or explicit synchronization. Bound repetition and preserve every observed failure rather than reporting only the successful rerun.

3. Repair the owning state, scheduling or fixture boundary once the cause is supported. Keep timeouts meaningful and do not replace a failed assertion with an unconditional wait or skip.

4. Run the original and distinguishing conditions again, recording actual repetitions and limits. If no mechanism is established, return the retained evidence and next experiment rather than a false stability claim.

## Acceptance

- The correction addresses an evidenced source of outcome variation.
- Failed repetitions and remaining nondeterminism remain visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
