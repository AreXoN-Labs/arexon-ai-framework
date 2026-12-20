---
name: specialist-incident-timeline-reconstruction
description: "Reconstruct an incident sequence from correlated evidence while preserving clock and observation uncertainty."
license: MIT
---

# Incident Timeline Reconstruction

## Activation
- Use when an assigned incident needs an explanation of what happened and when.
- Do not use for reopening a closed incident without new evidence or authorization.

## Procedure
1. Define the incident interval and evidence sources already permitted for the investigation. Preserve original event identities, versions and collection times, separating an event timestamp from when it was observed or reported.
2. Correlate requests, deployments, state transitions and recovery actions using stable identifiers. Account for clock skew, delayed ingestion and duplicated logs before sorting everything into a deceptively precise causal order.
3. Identify the first supported deviation and the observations that distinguish causes from consequences. Mark missing intervals or disputed ordering explicitly; an earlier timestamp alone does not establish that one event caused another.
4. Produce a concise sequence linked to source evidence and operator actions, including failed repairs and uncertain effects. Avoid reproducing private payloads or credentials in the timeline. State which conclusions are observed, inferred or unresolved, and propose additional collection only when it can resolve a concrete remaining decision.

## Acceptance
- Timeline entries resolve to exact evidence and preserve timestamp/observation distinctions.
- Causal conclusions and unknown intervals remain separate from simple chronological correlation.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
