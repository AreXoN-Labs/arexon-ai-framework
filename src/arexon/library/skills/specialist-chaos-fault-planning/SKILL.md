---
name: specialist-chaos-fault-planning
description: "Plan a bounded fault experiment that tests an explicit recovery hypothesis safely."
license: MIT
---

# Chaos Fault Planning

## Activation
- Use when a known failure mode needs evidence in an approved test environment.
- Do not use for unapproved production disruption or broad failure injection without a hypothesis.

## Procedure
1. State the recovery hypothesis, protected invariant and observable success/failure conditions before choosing a fault. Identify the exact environment and ownership so the experiment cannot affect unrelated services or user data.
2. Select the smallest fault that can discriminate the hypothesis, such as a delayed fixture response, unavailable owned dependency or interruption at a known publication boundary. Preserve standard platform controls rather than bypassing them to reach a scenario.
3. Define stop conditions, cleanup and evidence capture using the existing recovery path. Account for effects that cannot be undone and ensure the test does not require real secrets or external messages.
4. Run only the authorized experiment and compare observed recovery against the declared invariant. Retain failed or incomplete evidence. If containment, telemetry or recovery prerequisites are missing, prepare the scenario and mark execution unavailable instead of substituting an unrelated passing unit test or expanding operational authority.

## Acceptance
- The experiment has a bounded target, explicit stop/cleanup path and independently observable invariant.
- Results distinguish observed recovery from unexecuted or uncontrolled failure conditions.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
