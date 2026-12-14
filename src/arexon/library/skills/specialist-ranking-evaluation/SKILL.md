---
name: specialist-ranking-evaluation
description: "Evaluate ranked results using query-level relevance, candidate coverage and exposure boundaries."
license: MIT
---

# Ranking Evaluation

## Activation
- Use when ordered recommendations or search results are the product output.
- Do not use for classification where result order has no effect.

## Procedure
1. Define query or user units, candidate universe, relevance labels and displayed cutoff. Separate candidate retrieval coverage from the quality of ordering already retrieved candidates.
2. Create held-out queries with the required diversity and leakage boundary. Retain queries with no relevant candidate, missing labels and failed requests as visible categories.
3. Compute a rank-sensitive measure with explicit tie and duplicate handling. Keep candidate sets equal when isolating a reranker, or report candidate-generation changes separately.
4. Inspect head and tail failures and repetitive exposure. Logged interactions reflect earlier ranking policies and are not unbiased proof of user benefit; report label limitations before recommending a rollout or claiming improved outcomes.

## Acceptance
- Fixtures verify cutoff, tie, duplicate and empty-relevance semantics.
- Comparisons identify candidate-set changes and retain the original query denominator.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
