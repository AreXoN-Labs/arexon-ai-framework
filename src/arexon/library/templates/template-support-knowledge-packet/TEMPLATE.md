---
name: template-support-knowledge-packet
description: "Prepare a support article starter with applicability, verified steps, variants, and escalation."
license: MIT
---

# Support Knowledge Packet

## Activation

Use when a recurring customer symptom needs reliable self-service guidance. Exclude publishing an article or inventing a frequent support issue.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {customer_task: text, symptom_evidence: list, product_versions: list, prerequisites: list, permissions: list, verified_route: record}.

- outputs: {article_path: relative_path, search_title: text, applicability_check: text, steps: list, expected_results: list, escalation_route: record}.

- qualification: {normal_case: observation, wrong_version: observation, failed_step: observation, accessible_reading: check, resources: bounds, update_trigger: condition}.

1. Scope the article to one task or symptom and put the simplest verified route first. Distinguish usage mistakes, product failures, and unavailable account authority.

2. Record unexecuted variants and assign maintenance ownership. Avoid credential requests or recovery actions beyond what the intended customer can actually perform.

## Acceptance

- The article starter defines applicability, steps, expected observations, and escalation.

- Version limits, ownership, resources, and review triggers are explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
