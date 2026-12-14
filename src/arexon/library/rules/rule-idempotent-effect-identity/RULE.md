---
name: rule-idempotent-effect-identity
description: "Bind repeated effects to a stable scoped operation identity."
license: MIT
---

# Bind repeated effects to a stable scoped operation identity.

## Activation

Apply when an operation can be retried after uncertain completion. Do not apply to assuming repeated request text alone makes effects safe to repeat. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Define the logical operation identity and its project, caller and payload binding. Reusing an identifier with changed content must be a conflict rather than an implicit update to an already started effect.

2. Check the existing outcome before dispatch and preserve in-progress or unknown states. A new transport attempt should not create a new logical effect merely because the previous reply was lost.

3. Use the actual backend's receipt or reconciliation mechanism where available. Do not promise exactly-once behavior when the effect and receipt are not coordinated by a qualified mechanism.

4. Exercise compatible repetition, conflicting payload and a lost acknowledgment after an effect. Observe the effect count independently from returned status and retain uncertainty when safe reconciliation is unavailable.

## Acceptance

- Compatible repeats preserve the declared effect semantics.
- Conflicting identities and unknown completion remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
