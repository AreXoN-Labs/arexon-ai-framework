---
name: rule-domain-io-separation
description: "Keep domain decisions separate from hidden transport effects."
license: MIT
---

# Keep domain decisions separate from hidden transport effects.

## Activation

Apply when a domain operation mixes business decisions and filesystem or network access. Exclude adding layers to a simple pure helper.

## Execution

Expose the relevant input and effect boundary so the decision can be checked without starting a transport. Keep effect ownership in the existing adapter or operation owner; do not move required validation into a mock-only branch that production callers bypass.

## Verification

Exercise the same decision with controlled input and the actual adapter seam where available; pure tests do not qualify the transport.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
