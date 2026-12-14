---
name: rule-java-interrupt-restore
description: "Preserve Java interruption when a layer cannot propagate InterruptedException."
license: MIT
---

# Preserve Java interruption when a layer cannot propagate InterruptedException.

## Activation

Apply when a blocking Java call reports interruption. Exclude turning every exception into a cancellation result.

## Execution

Propagate interruption through the declared interface where possible. If a boundary must translate it, preserve the thread interruption signal according to the existing execution policy instead of swallowing the event and continuing the loop. Do not retry blocking work automatically after cancellation.

## Verification

Interrupt a controlled owned wait and inspect both the caller-visible outcome and whether the worker exits according to its cancellation contract.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
