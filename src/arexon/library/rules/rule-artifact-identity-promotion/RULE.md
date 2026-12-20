---
name: rule-artifact-identity-promotion
description: "Promote the reviewed artifact rather than rebuilding an assumed equivalent."
license: MIT
---

# Promote the reviewed artifact rather than rebuilding an assumed equivalent.

## Activation

Apply when a candidate moves between qualification and release stages. Exclude publishing or deploying merely because a digest is present.

## Execution

Bind the promotion to the exact reviewed artifact and its accepted scope. If rebuilding is necessary, record a new identity and renew only evidence affected by the changed inputs. Matching version labels are not proof that bytes or payload rights are unchanged.

## Verification

Compare the proposed delivered digest and contents with the reviewed candidate; preserve the existing publication authorization boundary.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
