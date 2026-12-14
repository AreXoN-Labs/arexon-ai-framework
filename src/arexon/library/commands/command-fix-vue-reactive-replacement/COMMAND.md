---
name: command-fix-vue-reactive-replacement
description: "Repair Vue state lost through destructuring or replacement."
license: MIT
---

# Repair Vue state lost through destructuring or replacement.

## Activation

Use when a Vue consumer stops reacting after state transformation. Exclude adding global state management without a sharing requirement.

## Preparation

Prepare the task context with `./arexon command command-fix-vue-reactive-replacement "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. Identify refs, proxies and plain values at the failing boundary. Reproduce a nested mutation and a whole-object replacement after the consumer is created.

2. Preserve reactivity through the supported ref-aware extraction or owner access. Keep pure derivation in computed state and external synchronization in a separately owned watcher.

3. Exercise later replacement, rapid asynchronous input changes and component removal. Check visible output and watcher cleanup instead of only immediate assignment values.

## Acceptance

- Supported mutations and replacements remain visible to the consumer.
- Watcher cleanup and stale-result handling preserve current identity.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
