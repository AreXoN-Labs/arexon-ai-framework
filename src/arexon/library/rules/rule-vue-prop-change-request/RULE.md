---
name: rule-vue-prop-change-request
description: "Use the Vue component contract to request parent-owned changes."
license: MIT
---

# Use the Vue component contract to request parent-owned changes.

## Activation

Apply when a child edits state supplied through props or model bindings. Exclude explicitly shared mutable domain objects whose ownership is documented.

## Execution

Emit the supported update event or use the declared model interface rather than silently mutating parent-owned values. Define local draft commit and cancel behavior if edits must remain independent temporarily. Avoid watchers that overwrite unsaved drafts whenever an unrelated parent render occurs.

## Verification

Exercise parent refresh, child edit and cancel through a small consumer; changes must follow the agreed ownership and event payload.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
