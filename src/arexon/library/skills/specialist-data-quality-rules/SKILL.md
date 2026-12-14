---
name: specialist-data-quality-rules
description: "Implement dataset quality rules with explicit severity, coverage and quarantine behavior."
license: MIT
---

# Data Quality Rules

## Activation
- Use when a pipeline needs operational checks for a defined quality risk.
- Do not use for a generic quality score without actionable failure handling.

## Procedure
1. Translate the consumer risk into observable checks such as key completeness, referential coverage, value ranges or freshness. Distinguish invariant violations from unusual but valid data; an anomaly threshold is not automatically a correctness rule.
2. Specify population, denominator and severity for each check. Define whether failure blocks a partition, quarantines records or emits a warning, and record any deliberate exception as scoped data rather than silently changing the rule.
3. Evaluate positive, negative and boundary fixtures, including an empty partition and an unavailable reference dataset. Missing evidence must remain incomplete instead of becoming a perfect quality score.
4. Attach results to the exact input and rule versions. Bound diagnostic samples and redact sensitive fields. When a rule changes, identify which published quality claims need recomputation and which unaffected evidence can be retained.

## Acceptance
- Each rule has a demonstrated failure outcome and a stated checked denominator.
- Unavailable inputs and changed rule versions cannot produce a stale or fabricated quality PASS.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
