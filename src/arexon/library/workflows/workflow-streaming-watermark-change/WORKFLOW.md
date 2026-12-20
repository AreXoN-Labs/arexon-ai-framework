---
name: workflow-streaming-watermark-change
description: "Change a streaming lateness policy with explicit result revision, retained-state, and consumer consequences."
license: MIT
---

# Streaming Watermark Change

## Activation

Use when a watermark or late-event policy needs an approved transition. Exclude starting stream infrastructure or silently rewriting historical results.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Freeze source events, current watermark behavior, retained state, and consumer expectations. Identify the difference between event time, arrival time, and source correction time.

2. Compare candidate lateness and finality policies using the same delayed, duplicate, and corrected events. If required corrections exceed retention, define a rebuild or unsupported boundary explicitly.

3. Implement assigned policy changes with bounded replay and sink reconciliation. Test state compatibility and whether previously final outputs can change under the new rule.

4. Request independent temporal-semantics review of replay results and downstream contracts. Resolve discrepancies before recommending a transition or historical restatement.

5. Return migration phases, consumer communication needs, and actual evidence. Keep production state conversion and live replay separately authorized and preserve unavailable historical recovery as unqualified.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Candidate policy behavior is explicit for delayed, duplicate, and corrected events.

- Consumer revisions and state migration follow reviewed evidence and authority.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
