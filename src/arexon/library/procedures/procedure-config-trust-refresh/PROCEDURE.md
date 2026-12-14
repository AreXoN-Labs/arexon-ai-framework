---
name: procedure-config-trust-refresh
description: "Refresh digest-scoped configuration trust after an approved change."
license: MIT
---

# Refresh digest-scoped configuration trust after an approved change.

## Activation

Use explicitly when a trusted host explicitly changes configuration or policy context. Do not use for activating discovered configuration or adding approvals to ordinary authorized work. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Describe the exact configuration plan and current project, action, resource and payload bindings. Use TrustedAdmissionHost from src/arexon/policies/admission.py only where this optional semantic approval seam is actually integrated.

2. An authorized live issuer can use trust_configuration and check_configuration for that plan. A stored receipt or JSON label cannot mint a current ticket or restore C02 platform grants.

3. When the host adopts a new config or policy digest, call change_context through its real issuer. Preserve revocation and narrowed resource ceilings rather than cloning an old ticket around the changed context.

4. Exercise an unchanged plan and a modified digest to confirm old trust no longer applies. Report the issuer's declared human identity separately from authentication assurance; metadata alone does not prove a person signed in.

## Acceptance

- Configuration trust applies only to the exact current plan and context.
- Discovery, imported receipts and stale tickets cannot activate changed configuration.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
