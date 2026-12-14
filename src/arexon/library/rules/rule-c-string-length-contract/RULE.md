---
name: rule-c-string-length-contract
description: "Keep C string termination and explicit lengths consistent."
license: MIT
---

# Keep C string termination and explicit lengths consistent.

## Activation

Apply when C APIs exchange strings or byte buffers. Exclude treating arbitrary binary data as a terminated string.

## Execution

Distinguish a byte length from a capacity and define whether the terminator is included. Do not use a lengthless string operation on a buffer whose termination is unestablished. Preserve embedded-zero behavior where the data contract permits binary content.

## Verification

Exercise full-capacity, empty and embedded-zero fixtures with bounded buffers; no read or write may exceed the declared storage.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
