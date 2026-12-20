---
name: workflow-retrieval-index-transition
description: "Transition a retrieval index or embedding version with comparable relevance and compatibility evidence."
license: MIT
---

# Retrieval Index Transition

## Activation

Use when an index change may alter retrieval quality or invalidate existing embeddings. Exclude rebuilding live indexes or assuming matching vector dimensions imply compatibility.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Freeze corpus, query set, relevance rules, existing index identity, and candidate configuration. Identify embedding, filtering, metadata, and consumer compatibility assumptions.

2. Build or plan an isolated candidate using authorized resources. If source coverage differs, reconcile that difference before interpreting ranking changes as a model improvement.

3. Compare relevance, missing-document cases, duplicates, latency, and resource use under equivalent conditions. Report actual counters only when available and preserve unknown measurements.

4. Obtain independent review of judgments, held-out boundaries, and migration behavior. Define fallback and rollback limits when old and new representations cannot safely mix.

5. Return candidate identity, relevance findings, transition phases, and unresolved prerequisites. Keep live index replacement and claims about downstream answer quality separate from bounded retrieval evidence.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- The comparison separates corpus changes, representation compatibility, and relevance effects.

- The transition plan preserves held-out integrity and explicit fallback limitations.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
