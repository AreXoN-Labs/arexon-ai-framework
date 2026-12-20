---
name: command-review-translation-meaning
description: "Review translation meaning before polishing its surface style."
license: MIT
---

# Review translation meaning before polishing its surface style.

## Activation

Use when a supplied source and target need a bilingual quality check. Exclude certified legal translation or unauthorized source rewriting.

## Preparation

Prepare the task context with `./arexon command command-review-translation-meaning "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Align source and target units and identify locale, audience and protected strings. Preserve placeholders and identifiers that must remain stable.

2. Check negation, modality, conditions, numbers and technical distinctions before fluency. Flag source ambiguity instead of resolving it through an unsupported target-language assumption.

3. Prioritize issues by consequence and propose targeted corrections with source locators. Recheck revised passages in context and preserve any need for qualified subject review.

## Acceptance

- Material meaning and required identifiers survive the translation.
- Consequential errors remain separate from optional stylistic preferences.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
