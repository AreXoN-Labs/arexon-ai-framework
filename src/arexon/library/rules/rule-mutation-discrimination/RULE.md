---
name: rule-mutation-discrimination
description: "Use semantic mutations to check a test oracle where justified."
license: MIT
---

# Use semantic mutations to check a test oracle where justified.

## Activation

Apply when confidence depends on tests catching a plausible nearby defect. Exclude requiring mutation testing for every low-impact edit.

## Execution

Choose a mutation tied to the requirement, such as dropping one required item or changing a boundary comparison. Apply it only to an owned fixture or approved test setup. A surviving mutation needs interpretation; dead code and equivalent transformations are not automatic product bugs.

## Verification

Show that the targeted incorrect behavior is rejected, and label any equivalent or unreachable mutation separately from an untested requirement.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
