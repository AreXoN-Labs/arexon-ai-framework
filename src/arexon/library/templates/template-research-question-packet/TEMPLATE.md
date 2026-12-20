---
name: template-research-question-packet
description: "Prepare a decision-focused research starter with subquestions, sources, uncertainty, and stopping rules."
license: MIT
---

# Research Question Packet

## Activation

Use when a research request needs an answerable and reviewable investigation plan. Exclude broad background collection without a decision or automatic source acquisition.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {decision: text, owner: role, alternatives: list, population: definition, time_scope: interval, existing_evidence: list}.

- outputs: {question_tree: path, source_plan: table, claim_evidence_map: path, uncertainty_register: path, recommendation: path}.

- qualification: {question_coverage: check, primary_support: check, counterevidence: check, unresolved_conflicts: list, resources: bounds, refresh_trigger: condition}.

1. Separate descriptive, comparative, causal, and forecasting subquestions because their evidence burdens differ. Define useful exclusions and access constraints before promising a definitive answer.

2. Set a stopping rule based on decision relevance and uncertainty. Require actual current primary evidence for consequential legal, medical, or financial details rather than relying on memory.

## Acceptance

- Subquestions map to a decision, source needs, and explicit evidence limits.

- The starter includes counterevidence, stopping rules, resources, and refresh triggers.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
