---
name: template-literature-review-packet
description: "Define a bounded literature-review starter with reproducible screening and evidence synthesis."
license: MIT
---

# Literature Review Packet

## Activation

Use when a review needs an explicit corpus and eligibility protocol. Exclude claiming exhaustive retrieval without demonstrated search coverage.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {question: text, corpus_identity: text, search_scope: record, eligibility: rules, date_bounds: interval, full_text_access: record}.

- outputs: {screening_ledger: path, duplicate_map: path, extraction_table: path, synthesis_map: path, exclusion_counts: table, limitations: path}.

- qualification: {count_reconciliation: check, eligibility_consistency: check, citation_support: check, negative_cases: list, resources: bounds, update_trigger: condition}.

1. Freeze eligibility before outcome interpretation and preserve one traceable disposition per record. Keep unavailable full text separate from excluded evidence.

2. Choose a synthesis structure matching the studies actual questions and methods. Preserve contradiction, indirectness, and source-quality limits instead of counting papers as votes.

## Acceptance

- The packet supports complete accounting for the supplied corpus and justified synthesis.

- Retrieval, access, protocol-change, and update limits are visible.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
