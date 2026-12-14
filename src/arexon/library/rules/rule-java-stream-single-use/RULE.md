---
name: rule-java-stream-single-use
description: "Do not reuse a consumed Java Stream."
license: MIT
---

# Do not reuse a consumed Java Stream.

## Activation

Apply when a stream is inspected before its terminal operation. Exclude multiple traversals over an explicitly reusable collection.

## Execution

Keep a Stream to one traversal and create a fresh stream from a stable reusable source when another pass is truly required. Do not catch a consumed-stream failure and substitute empty output. A supplier must actually produce new streams rather than repeatedly returning the same one.

## Verification

Use a representative filter/terminal sequence and confirm required values survive; repeated traversal must follow the documented source lifetime.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
