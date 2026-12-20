---
name: rule-fixture-version-binding
description: "Bind golden fixtures to the contract version they represent."
license: MIT
---

# Bind golden fixtures to the contract version they represent.

## Activation

Apply when saved expected data outlives a schema or behavior revision. Exclude regenerating all goldens from current implementation automatically.

## Execution

Record why a fixture is expected and which supported version it exercises. Review changed acceptance independently before replacing golden bytes; otherwise a defect can rewrite its own oracle. Keep historical compatibility fixtures separate from new-version outputs.

## Verification

Change the implementation without updating the requirement and verify the golden failure remains meaningful rather than automatically refreshed.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
