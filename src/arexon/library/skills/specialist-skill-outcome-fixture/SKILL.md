---
name: specialist-skill-outcome-fixture
description: "Design a realistic fixture that can expose whether a specialist procedure improves the intended task."
license: MIT
---

# Skill Outcome Fixture

## Activation

Use when a candidate skill needs independent outcome evaluation beyond structural validation. The outcome is to design a realistic fixture that can expose whether a specialist procedure improves the intended task. Exclude grading an author against the exact prose or revealing expected answers to the evaluator.

## Procedure

1. Define the specialist outcome and failure mechanisms before writing the fixture. Choose licensed public or synthetic inputs with enough ambiguity and constraints to require the intended decisions.

2. Prepare a realistic user request, minimal raw artifacts, permitted resources, and observable acceptance rubric. Include at least one counterexample where generic completion or a plausible shortcut would produce a wrong result.

3. Freeze the fixture and scoring rules before evaluation. Keep the expected answer and author conclusions separate from the independent evaluator prompt so the trial does not merely reproduce supplied judgments.

4. Record actual outputs, tool conditions, evaluator identity type, outcomes, and limitations. Distinguish structural checks, routing correctness, and task quality; one successful fixture does not establish universal effectiveness or parity.

## Acceptance

- The fixture tests a meaningful specialist decision with frozen observable acceptance and a failure case.

- Evaluation records preserve independence, actual outputs, conditions, and bounded conclusions.

## Provenance

Original AreXoN Labs procedure under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Catalog inclusion does not establish effectiveness, source equivalence, or permission for external actions.
