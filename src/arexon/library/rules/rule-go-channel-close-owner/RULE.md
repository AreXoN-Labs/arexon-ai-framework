---
name: rule-go-channel-close-owner
description: "Assign one closing owner to each Go channel."
license: MIT
---

# Assign one closing owner to each Go channel.

## Activation

Apply when multiple Go producers or cancellation paths share a channel. Exclude closing caller-owned channels as generic cleanup.

## Execution

Identify the sender-completion boundary that knows no future send is possible. Keep consumer cancellation separate from closing a channel still used by producers, and do not infer safety from a buffer being temporarily empty. Preserve supported cancellation signaling independently.

## Verification

Coordinate a pending sender with consumer exit and verify no send-on-closed-channel path or permanently blocked owned producer remains.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
