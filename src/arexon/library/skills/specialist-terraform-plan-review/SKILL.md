---
name: specialist-terraform-plan-review
description: "Review an exact Terraform plan for unintended replacement, access or state consequences."
license: MIT
---

# Terraform Plan Review

## Activation
- Use when an existing Terraform configuration has a concrete proposed plan.
- Do not use for running apply or installing providers as an incidental review step.

## Procedure
1. Record configuration revision, provider selections, backend and workspace identity for the reviewed plan. Treat plan/state files as potentially sensitive artifacts and avoid copying their payload into public logs.
2. Inspect additions, replacements and destruction with the resource's actual ownership and dependencies. A familiar resource name does not prove that the correct account, region or workspace was selected.
3. Check variables, unknown-at-plan-time values, lifecycle settings and resource moves against the intended change. Identify where provider behavior or missing observation prevents a complete impact assessment.
4. Compare the plan with acceptance requirements and an appropriate approved fixture or prior state observation. Report exact destructive or privilege-changing consequences and unresolved fields. A reviewed plan cannot authorize a different regenerated plan; source or state drift requires a new scoped evaluation before application.

## Acceptance
- The reviewed plan is tied to exact configuration/provider/backend identity and intended resource ownership.
- Unintended replacement, destruction or access changes are surfaced with unresolved values rather than silently approved.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
