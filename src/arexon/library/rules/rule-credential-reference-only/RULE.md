---
name: rule-credential-reference-only
description: "Pass credential references instead of exposing values in ordinary descriptors."
license: MIT
---

# Pass credential references instead of exposing values in ordinary descriptors.

## Activation

Apply when configuration or task metadata refers to a credential. Exclude migrating or inspecting unrelated credential stores.

## Execution

Keep secret retrieval inside the authorized trusted connector that owns it. A descriptor should name the existing reference and required scope rather than embed raw credentials in task JSON, callbacks, examples or receipts. Preserve missing credentials as unavailable without reading another project fallback.

## Verification

Inspect ordinary exported metadata with an inert canary and verify only the permitted reference remains, not the secret value.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
