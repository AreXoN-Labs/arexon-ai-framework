---
name: command-reconcile-meeting-decisions
description: "Separate real meeting decisions from suggestions and unassigned actions."
license: MIT
---

# Separate real meeting decisions from suggestions and unassigned actions.

## Activation

Use when supplied notes or transcript need an accurate operational record. Exclude sending the record or inventing consensus.

## Preparation

Prepare the task context with `./arexon command command-reconcile-meeting-decisions "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Pin meeting purpose, date and source completeness. Mark uncertain speakers and missing segments instead of reconstructing agreement from context.

2. Extract decisions, proposals, open questions and status statements separately. Retain the conditions and rationale that constrain a decision application.

3. Record concrete actions with supported owners and dates, leaving missing assignments unresolved. Cross-check source locators and remove unnecessary personal detail from the resulting summary.

## Acceptance

- Decisions and proposed actions have accurate source-supported status.
- Unagreed owners or dates are not fabricated.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
