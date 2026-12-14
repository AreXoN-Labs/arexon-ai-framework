---
name: specialist-distributed-trace-diagnosis
description: "Use correlated traces to localize latency or failure without treating missing spans as absent work."
license: MIT
---

# Distributed Trace Diagnosis

## Activation
- Use when a concrete distributed request has trace or span observations.
- Do not use for claiming end-to-end coverage from one sampled successful trace.

## Procedure
1. Define the request identity and time interval relevant to the symptom. Collect only authorized trace metadata, preserving service/version and sampling context while avoiding sensitive baggage or payloads.
2. Reconstruct parent/child relationships and critical waiting intervals. Distinguish exclusive work from nested duration, asynchronous overlap and clock skew; summing every span duration can overcount end-to-end time.
3. Compare a failing or slow request with a genuinely comparable control. Check dropped spans, propagation breaks, retries and uninstrumented dependencies before assigning the entire unexplained interval to one service.
4. Test the leading explanation using a focused existing metric, log or synthetic fixture. Report which boundary was observed and which remains inferred. A trace label or successful child span does not prove a task's semantic correctness, and incomplete sampling cannot certify that no external call occurred.

## Acceptance
- The diagnosis explains the observed critical path without double-counting nested or concurrent spans.
- Dropped/uninstrumented intervals and unverified causal explanations remain visible.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
