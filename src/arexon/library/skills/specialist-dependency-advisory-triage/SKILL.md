---
name: specialist-dependency-advisory-triage
description: "Assess a dependency advisory against exact installed artifacts and reachable use."
license: MIT
---

# Dependency Advisory Triage

## Activation
- Use when a reported vulnerability may affect a component actually used by the project.
- Do not use for claiming safety or exploitability from a package name alone.

## Procedure
1. Identify the exact component version, origin, build options and delivered artifact. Check whether the project actually ships or executes the affected component rather than assuming every transitive inventory row is exposed.
2. Use current authoritative advisory and supplier evidence already provided or available through the approved research path. Record retrieval dates and distinguish upstream version labels from vendor backports or modified builds.
3. Trace the affected feature to reachable inputs and deployment conditions. Separate confirmed affected scope, plausible exposure and unresolved applicability; absence of a local reproduction does not prove the advisory irrelevant.
4. Compare a patched upgrade, supported mitigation or removal of the unused component against compatibility and regression requirements. Preserve the existing working reference and do not download an unauthenticated verifier as a shortcut. Report the decision and remaining evidence without inventing CVE severity, a clean bill of health or a verified exploit.

## Acceptance
- The advisory assessment resolves exact artifact identity and the affected feature's reachable conditions.
- A proposed repair has scoped compatibility/regression evidence, while backports or applicability gaps remain visible.

## Provenance
Record the exact boundary, configuration and non-destructive test evidence. Unresolved exploitability and external coverage remain UNKNOWN; design references identify related inventory metadata rather than copied security procedures.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
