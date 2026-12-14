---
name: rule-query-plan-representativeness
description: "Evaluate a query plan against representative data and parameters."
license: MIT
---

# Evaluate a query plan against representative data and parameters.

## Activation

Apply when an index or query rewrite is justified by a plan. Exclude running an effect-bearing explain variant on production without authority.

## Execution

Pin query shape, parameters, statistics and relevant data distribution. A tiny empty table plan can choose differently from the actual workload. Distinguish estimated work from observed execution and use only the permitted explain or test mechanism. Preserve result correctness when comparing alternatives.

## Verification

Compare the affected result and plan under a representative bounded fixture, recording which costs were estimated versus measured.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
