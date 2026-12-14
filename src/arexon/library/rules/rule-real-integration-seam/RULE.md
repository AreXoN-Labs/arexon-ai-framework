---
name: rule-real-integration-seam
description: "Distinguish a real adapter test from a replaced dependency."
license: MIT
---

# Distinguish a real adapter test from a replaced dependency.

## Activation

Apply when a test is described as integration or native qualification. Exclude rejecting useful unit doubles because a service is unavailable.

## Execution

List which boundaries actually execute and which are stubbed. Invoke the supported public adapter when qualifying it, and keep fixture callbacks from being labeled as real model, transport or installed-provider execution. A successful import alone does not establish a user flow.

## Verification

Record actual entry point, dependency mode and observable result; required unavailable seams remain explicitly unexecuted.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
