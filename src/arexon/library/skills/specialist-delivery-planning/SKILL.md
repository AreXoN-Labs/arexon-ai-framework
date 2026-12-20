---
name: specialist-delivery-planning
description: "Prepare a dependency-aware delivery slice with acceptance evidence, migration implications and release limits."
---

# Delivery planning

- Scope: The next approved delivery outcome, using existing implementation and remaining acceptance work rather than a complete project restart.

1. Select the smallest coherent slice that users can actually exercise. Reconcile working components, integration gaps and decisions that genuinely affect that slice; separate unrelated future platform or distribution work.
2. Define the artifact, supported environment and user path. Include installation or migration consequences where they apply, and preserve a known working reference when changing delivered behavior.
3. Arrange implementation, integration and independent review around technical dependencies. State what constitutes completion and how unresolved tests or external prerequisites will be reported. Do not transform every small reversible action into another approval gate.
4. Prepare evidence for the exact proposed artifact and assess remaining risk. Feature implementation, local qualification and public release are different states; a plan or successful unit suite cannot substitute for the missing state.

Return the executable slice, responsibilities, acceptance evidence and honest limits. Publication or deployment follows its existing authorization boundary, not the mere existence of a delivery plan.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
