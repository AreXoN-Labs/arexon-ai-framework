---
name: rule-node-buffer-view-ownership
description: "Treat Node buffer slices as potentially shared mutable views."
license: MIT
---

# Treat Node buffer slices as potentially shared mutable views.

## Activation

Apply when buffers are sliced, pooled or transferred between consumers. Exclude copying immutable content without a sharing hazard.

## Execution

Check whether the chosen Buffer or typed-array operation creates a view or copies bytes. Detach when the producer may reuse backing storage before consumption completes. Preserve offsets and lengths so a pooled allocation cannot expose unrelated bytes outside the intended payload.

## Verification

Mutate or recycle the producer buffer after handoff in an owned fixture and verify the consumer sees only the promised content.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
