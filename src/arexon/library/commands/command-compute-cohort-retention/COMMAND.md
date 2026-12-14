---
name: command-compute-cohort-retention
description: "Compute cohort retention without treating unobserved periods as churn."
license: MIT
---

# Compute cohort retention without treating unobserved periods as churn.

## Activation

Use when retention reporting mixes eligibility, activity windows or censoring. Exclude claiming future retention from incomplete observation.

## Preparation

Prepare the task context with `./arexon command command-compute-cohort-retention "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Define cohort entry, retained activity and the observation cut. Distinguish calendar periods from elapsed periods and identify units not yet eligible for later windows.

2. Compute retention by eligible cohort members rather than filling unavailable follow-up with zero. Keep reactivation and multiple qualifying events under explicit rules.

3. Cross-check a small cohort by hand and test late events and incomplete windows. Report coverage and censoring alongside the retained fraction.

## Acceptance

- Each cohort-period denominator contains only eligible observed units.
- Unobserved follow-up and actual inactivity remain distinct.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
