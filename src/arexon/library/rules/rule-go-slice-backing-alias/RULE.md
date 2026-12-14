---
name: rule-go-slice-backing-alias
description: "Account for shared Go slice backing arrays before mutation."
license: MIT
---

# Account for shared Go slice backing arrays before mutation.

## Activation

Apply when slices are returned, retained or sent across goroutines. Exclude copying immutable data without any mutable sharing.

## Execution

Distinguish slice headers from the backing array they reference. A reslice or shallow container copy may still expose shared elements; detach the required data or synchronize its owner before mutation. Consider append capacity when assessing whether an operation shares storage.

## Verification

Mutate one view after transfer in a controlled fixture and verify the other changes only where sharing is part of the stated contract.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
