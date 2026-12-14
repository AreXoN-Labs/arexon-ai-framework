---
name: rule-measure-hotpath-before-change
description: "Locate the measured hot path before optimizing adjacent code."
license: MIT
---

# Locate the measured hot path before optimizing adjacent code.

## Activation

Apply when a change is justified by latency or throughput. Exclude rewriting code because a construct merely looks expensive.

## Execution

Define the workload and observation boundary, then measure the existing path with available project tools. Distinguish cold initialization from repeated operation and identify the dominating cost. Keep a required correctness check before choosing a narrower intervention.

## Verification

Compare the same workload after the change and include shifted preparation cost; do not generalize a single favorable run into a universal speed claim.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
