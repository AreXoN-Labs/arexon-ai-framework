---
name: specialist-react-native-bridges
description: "Keep React Native host boundaries and cleanup explicit. Use when React Native modules or components cross JavaScript and native boundaries."
license: MIT
---

# Keep React Native host boundaries and cleanup explicit

## Activation

Use when React Native modules or components cross JavaScript and native boundaries. Do not use for introducing a native module when supported JavaScript facilities already meet the task.

## Procedure

1. Identify the installed React Native architecture and the module interface actually used. Do not mix assumptions from legacy bridges and newer typed/native interfaces without checking the project supported configuration.

2. Define argument conversion, ownership and result failure shapes at the boundary. Keep thread-affine native operations on their required executor and expose unsupported capability as unavailable rather than a silent no-op.

3. Pair native listeners and resources with the JavaScript owner lifetime. Bound event delivery and prevent a retained callback from updating a replaced component or task context.

4. Exercise JavaScript contract tests and the real native host separately when permitted. Include malformed values, native rejection and reload or unmount cleanup without treating mocks as platform qualification.

## Variant and failure path

A development reload can recreate JavaScript consumers while native state persists. Reconcile module and subscription identity explicitly, and test that listeners are neither duplicated nor incorrectly reused after reconnection.

## Acceptance

- Boundary inputs, native failures and unsupported capabilities have observable outcomes.
- Reload and cleanup tests preserve current consumer identity, with unexecuted platform behavior clearly reported.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
