---
name: rule-rust-fallible-drop-boundary
description: "Keep required fallible finalization observable before Rust Drop."
license: MIT
---

# Keep required fallible finalization observable before Rust Drop.

## Activation

Apply when a resource needs a final flush, commit or close that can fail. Exclude moving all ordinary destructor cleanup into manual calls.

## Execution

Expose an explicit fallible completion method when callers must observe finalization errors. Keep Drop as a safe fallback appropriate to the type, not the only place a required commit happens. Preserve partial-effect status if completion fails after work began.

## Verification

Test an injected finalization error through the public completion path and verify leaving scope does not turn it into a successful committed result.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
