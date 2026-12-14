---
name: specialist-json-schema-contract-review
description: "Review JSON Schema behavior against the actual validator dialect."
license: MIT
---

# Review JSON Schema behavior against the actual validator dialect.

## Activation

Use when a JSON Schema or its consumers change validation semantics. Do not use for assuming every validator implements every declared keyword identically. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the schema dialect and supported validator version. Trace references and composition keywords through the existing implementation rather than reading a familiar keyword name as a guarantee.

2. Separate property declaration from required presence and unknown-property policy. Check how null, empty collections and alternative branches interact with the intended contract.

3. Build discriminating valid and invalid fixtures, including an object satisfying overlapping alternatives. Use the existing approved validator without fetching remote schemas or installing another engine as a side effect.

4. Compare observed validation errors and accepted values with the stated contract. Mark unsupported keywords or unresolved references explicitly; successful schema parsing alone does not qualify validation of actual payloads.

## Acceptance

- Fixtures distinguish the promised accepted and rejected populations.
- Dialect support and reference resolution remain evidence-backed rather than inferred.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
