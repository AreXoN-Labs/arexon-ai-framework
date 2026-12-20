---
name: workflow-metric-definition-transition
description: "Transition a shared metric definition with worked examples, consumer mapping, and historical reporting decisions."
license: MIT
---

# Metric Definition Transition

## Activation

Use when a metric semantic change affects multiple dashboards or decisions. Exclude silently replacing historical values or choosing a preferred total first.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Inventory existing definitions, consumers, grain, calendars, exclusions, and source lineage. Determine whether differences reflect legitimate use cases or inconsistent implementations.

2. Prepare competing definitions with worked edge cases on one frozen input. Let the decision owner resolve semantic tradeoffs before query changes make a choice implicit.

3. Implement the accepted definition at assigned boundaries and reconcile counts, denominators, and nonadditive behavior. Decide whether a new name or version is needed.

4. Obtain independent review of arithmetic, semantic scope, and consumer impact. Treat historical restatement and current-period adoption as separate decisions with different consequences.

5. Return the definition, migration map, actual comparisons, and remaining consumers. Keep publication and historical data replacement outside execution unless specifically authorized.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- The chosen definition is reproducible and semantically explicit.

- Consumers and historical reporting follow an approved, evidenced transition plan.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
