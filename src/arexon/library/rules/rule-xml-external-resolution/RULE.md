---
name: rule-xml-external-resolution
description: "Keep untrusted XML from resolving external resources."
license: MIT
---

# Keep untrusted XML from resolving external resources.

## Activation

Apply when a touched XML parser accepts externally supplied documents. Exclude enabling resolution merely because a document declares a reference.

## Execution

Use the actual parser safe configuration and supported entity limits. Do not fetch a file, URL or alternate parser to make an untrusted reference resolve automatically. Namespace identity and required document content remain separate from permission to access referenced resources.

## Verification

Use an inert external-reference fixture and observe that the forbidden resolver is not invoked; label unavailable parser behavior explicitly.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
