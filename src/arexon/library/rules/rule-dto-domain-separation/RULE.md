---
name: rule-dto-domain-separation
description: "Keep transport DTO defaults from silently becoming domain facts."
license: MIT
---

# Keep transport DTO defaults from silently becoming domain facts.

## Activation

Apply when wire records and domain objects share mutable or defaulted fields. Exclude creating duplicate models without differing contracts.

## Execution

Map validated transport values to the domain deliberately. A missing wire field may need an error or migration rather than a convenient constructor default. Keep serialization compatibility and domain invariants separate so an old payload cannot create a new supposedly observed value.

## Verification

Test an omitted field, an explicit empty value and an old supported payload through the mapping boundary.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
