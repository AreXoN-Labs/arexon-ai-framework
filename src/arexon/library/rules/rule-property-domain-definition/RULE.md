---
name: rule-property-domain-definition
description: "Define the legal generated domain before claiming a property."
license: MIT
---

# Define the legal generated domain before claiming a property.

## Activation

Apply when property-based tests generate structured inputs. Exclude adding a generator to a trivially enumerated finite example.

## Execution

State which generated values are valid and which should be rejected. Preserve meaningful shrink behavior and avoid filtering almost every input until only easy cases remain. A property over malformed or unreachable objects may test a different contract than real callers use.

## Verification

Check at least one valid boundary and one rejected example; retain the minimal counterexample and the generator assumptions.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
