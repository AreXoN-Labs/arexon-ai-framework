---
name: procedure-security-fix-verification
description: "Verify a bounded security repair against its original exploit mechanism."
license: MIT
---

# Verify a bounded security repair against its original exploit mechanism.

## Activation

Use when an authorized finding has a concrete reproducible boundary failure. Exclude live exploitation or broad probing beyond the approved resources. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Retain a minimal inert reproducer and name the protected asset, input boundary and failed invariant. Avoid real secrets, destructive payloads and unrelated discovery when a synthetic case suffices.

2. Add the negative check at the enforcement seam and implement the owning correction. Do not repair only a user-interface symptom when an alternate supported entry still reaches the effect.

3. Exercise the original counterexample, a legitimate neighboring input and a plausible alternate representation. Observe that rejection occurs before the protected action rather than accepting an error after the action already happened.

4. Reconcile the exact fix with independent review and relevant regression. Report untested entry points, historical exposure and any external remediation separately; a local repair does not prove that prior leaked data was recovered.

## Acceptance

- The original mechanism fails safely without blocking the intended valid use.
- Coverage and unresolved exposure remain tied to the exact reviewed artifact.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
