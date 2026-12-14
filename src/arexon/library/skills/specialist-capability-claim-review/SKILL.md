---
name: specialist-capability-claim-review
description: "Review a capability statement against actual implementation, execution, and qualification evidence."
license: MIT
---

# Capability Claim Review

## Activation

Use when an AreXoN report or catalog risks conflating planned, implemented, and verified behavior. The outcome is to review a capability statement against actual implementation, execution, and qualification evidence. Exclude changing capability status from document presence or aggregate test counts alone.

## Procedure

1. Extract the exact capability claim, original acceptance criterion, affected revision, platform, and execution context. Separate product behavior from supporting tests, contracts, adapters, and documentation.

2. Trace implementation evidence and actual observed outcomes independently. A passing source test, installed component, or configuration entry may support a bounded claim without qualifying the full user flow.

3. Compare the claim to all original criterion parts and preserve blocked, skipped, partial, and unexecuted portions. Keep functional, platform, implementation, and comparison axes distinct where the project register defines them.

4. Propose the narrowest accurate wording and evidence locator, naming what would close remaining gaps. Never treat a new artifact count or renamed package as proof of additional product capability.

## Acceptance

- Every material claim has scope, revision, criterion, observed evidence, and limitations.

- Proposed wording preserves separate status axes and does not promote missing evidence to success.

## Provenance

Original AreXoN Labs procedure under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Catalog inclusion does not establish effectiveness, source equivalence, or permission for external actions.
