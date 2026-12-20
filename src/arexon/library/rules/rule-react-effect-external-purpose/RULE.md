---
name: rule-react-effect-external-purpose
description: "Use React effects for external synchronization rather than pure derivation."
license: MIT
---

# Use React effects for external synchronization rather than pure derivation.

## Activation

Apply when a new effect only computes render data from existing inputs. Exclude necessary lifecycle integration with an external system.

## Execution

Derive pure values during rendering or through the established memoization policy when measured cost warrants it. An effect that stores derived state introduces an extra update and a temporary stale value. Keep actual subscriptions or imperative resource ownership in effects with truthful dependencies.

## Verification

Change the source inputs and verify the rendered value does not require an avoidable second synchronization step or create a feedback loop.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
