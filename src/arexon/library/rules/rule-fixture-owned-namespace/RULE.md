---
name: rule-fixture-owned-namespace
description: "Give mutable test fixtures an explicit disposable namespace."
license: MIT
---

# Give mutable test fixtures an explicit disposable namespace.

## Activation

Apply when tests create or modify files and application state. Exclude copying the repository or a whole runtime for isolation.

## Execution

Use the smallest owned temporary inputs and record which paths the fixture may change. Keep pre-existing user fixtures read-only and avoid a cleanup routine that infers ownership solely from a familiar filename. Preserve failed artifacts only when needed for diagnosis.

## Verification

Run cleanup after a controlled failure and verify unrelated sentinel content remains unchanged and required owned resources are released.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
