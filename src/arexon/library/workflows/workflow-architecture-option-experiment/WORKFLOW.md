---
name: workflow-architecture-option-experiment
description: "Resolve an architecture uncertainty through a decision-focused executable experiment."
license: MIT
---

# Resolve an architecture uncertainty through a decision-focused executable experiment.

## Activation

Use when viable architecture alternatives depend on an unproven technical assumption. Exclude comparing diagrams or rewriting the whole system before testing the assumption. This opt-in blueprint starts no engine, agent or service and grants no permissions.

## Procedure

1. Name the decision and the assumption most likely to change it. Select a representative caller task and a difficult case shared by viable options, keeping the decision criterion independent of the preferred design.

2. Prepare the smallest permitted slices with explicit input, output and resource boundaries. Use existing tools and preserve the working system rather than copying the environment or installing speculative infrastructure.

3. Exercise equivalent behavior and failure handling, including glue code, migration and resource costs. If observations are ambiguous, retain that uncertainty instead of selecting whichever microbenchmark favors the proposed architecture.

4. Have an independent reviewer assess whether the experiment actually discriminates the assumption. Record the chosen or deferred option and reversal trigger, integrating only authorized scope; one successful path is not a full architecture qualification.

Keep phase evidence in the existing task record; reuse only observations still bound to current inputs and artifacts.

## Acceptance

- The decision follows a discriminating observation rather than preference alone.
- Costs, unsupported cases and reconsideration conditions remain visible.

## Provenance

Original MIT workflow, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Actual execution, skill effectiveness and platform qualification remain separate evidence.
