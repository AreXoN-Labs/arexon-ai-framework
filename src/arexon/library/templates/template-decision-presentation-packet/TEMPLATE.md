---
name: template-decision-presentation-packet
description: "Define a presentation starter that maps a decision argument to slides and evidence."
license: MIT
---

# Decision Presentation Packet

## Activation

Use when a supplied evidence packet needs an audience-specific decision deck. Exclude rendering, publishing, or inventing brand assets automatically.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {decision: text, audience: definition, speaking_time: duration, evidence_packet: identities, brand_constraints: list, objections: list}.

- outputs: {storyboard: path, slide_purposes: table, evidence_map: table, speaker_notes: path, asset_list: path, deck_path: relative_path}.

- qualification: {argument_check: observation, claim_support: check, timing: trial_or_estimate, visual_readability: check, resources: bounds, revision_handoff: record}.

1. Assign one advancing purpose to each slide and preserve the reasoning needed for the decision. Use visuals to explain evidence rather than decorate unsupported claims.

2. Keep source locators, units, uncertainty, and asset rights visible. Distinguish narrative review from rendered layout, accessibility, and actual rehearsal evidence.

## Acceptance

- The starter connects audience decision, slide argument, and supporting evidence.

- Production resources, timing assumptions, rights, and revision handoff are explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
