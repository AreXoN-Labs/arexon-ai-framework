---
name: specialist-library-activation-design
description: "Define discriminating activation and dependency metadata for a bounded specialist skill."
license: MIT
---

# Library Activation Design

## Activation

Use when an original skill needs discoverable routing without attracting unrelated tasks. The outcome is to define discriminating activation and dependency metadata for a bounded specialist skill. Exclude modifying selector algorithms or declaring a skill effective from metadata alone.

## Procedure

1. Identify the specialist outcome, realistic positive requests, neighboring skills, and common misroutes. Define the exact need that makes this procedure useful rather than listing every domain keyword.

2. Write a concise activation description and meaningful exclusions. Separate mandatory dependencies needed to execute the workflow from optional references that merely provide background.

3. Check dependency identifiers against the actual catalog and verify acyclic closure. Preserve permission boundaries: selecting a skill cannot authorize network access, publication, transactions, or hidden execution.

4. Prepare positive, neighboring-negative, and ambiguous routing examples with expected rationale. Validate metadata structure separately from semantic routing and actual task effectiveness, keeping all unexecuted qualifications explicit.

## Acceptance

- Activation identifies a specific need and excludes plausible neighboring tasks.

- Dependencies are resolvable and acyclic, with routing examples and qualification limits documented.

## Provenance

Original AreXoN Labs procedure under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Catalog inclusion does not establish effectiveness, source equivalence, or permission for external actions.
