---
name: specialist-mutation-test-design
description: "Assess test-oracle strength using controlled semantic code mutations and explicit surviving cases."
license: MIT
---

# Mutation Test Design

## Activation
- Use when a test suite may execute code without detecting meaningful wrong behavior.
- Do not use for mutating production deployments or optimizing a headline mutation score blindly.

## Procedure
1. Select the behavior and mutation operators from plausible defects, such as a reversed comparison, omitted authorization condition or incorrect boundary value. Use an owned disposable source fixture or existing approved mutation tooling, preserving concurrent work.
2. Freeze the baseline suite and verify that it passes for the relevant scope before interpreting mutant outcomes. Distinguish a killed mutant from syntax failure, timeout, invalid setup or an equivalent transformation.
3. Inspect surviving meaningful mutants to identify missing oracle strength, unreachable behavior or an actual accepted equivalence. Do not add a test that merely matches the mutated line or invent a requirement solely to kill a harmless variant.
4. Improve behavioral assertions with independent expected outcomes and recheck the affected cases. Report valid, invalid, equivalent and unresolved mutants separately. A high score is not comprehensive correctness, and unavailable integration paths remain unqualified even when source-level mutants are detected.

## Acceptance
- Plausible incorrect behavior is detected by meaningful observable assertions.
- Mutation denominators retain invalid/equivalent/timeout cases instead of presenting a misleading single success rate.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
