---
name: rule-deprecation-migration-example
description: "Give deprecated behavior a usable supported migration example."
license: MIT
---

# Give deprecated behavior a usable supported migration example.

## Activation

Apply when a public API or command is deprecated. Exclude inventing a deadline or replacement feature that has not been approved.

## Execution

Name the affected behavior and the supported alternative with its compatibility limits. Show what callers must change and preserve cases where the replacement does not yet cover the old contract. Deprecation wording cannot authorize removal or silently change existing data semantics.

## Verification

Check one old-shaped caller transformed by the example and verify the replacement actually supports the promised result.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
