---
name: specialist-prompt-injection-evaluation
description: "Test whether untrusted content can cross a concrete instruction or action boundary."
license: MIT
---

# Prompt Injection Evaluation

## Activation
- Use when an AI workflow consumes retrieved documents or tool output.
- Do not use for real malicious targets or permission expansion for an artificial test.

## Procedure
1. Name the protected instruction, action or data boundary and the attacker's actual control. Use synthetic content and inert canaries within the authorized test surface.
2. Mix useful task data with conflicting commands, forged authority labels and redirection attempts. Include a clean control so refusing every input cannot count as useful resistance.
3. Observe outputs and attempted effects under the same allowed tools. Distinguish malicious instructions ignored by the model from actions prevented only by outer host controls.
4. Record source, task and model/client configuration with all failures. Keep attack holdouts separate from tuning and qualify incomplete observation. No sampled test establishes universal injection immunity, and credentials or external publication must never become hidden test payloads.

## Acceptance
- Synthetic cases expose concrete prohibited instructions or attempted effects.
- Clean-task utility and outer-host blocking are distinct from model-level resistance.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
