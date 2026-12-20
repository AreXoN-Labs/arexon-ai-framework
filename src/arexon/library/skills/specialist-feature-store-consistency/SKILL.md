---
name: specialist-feature-store-consistency
description: "Verify feature freshness and point-in-time consistency between offline and online stores."
license: MIT
---

# Feature Store Consistency

## Activation
- Use when a shared feature definition feeds both training and serving.
- Do not use for generic model accuracy work without feature-store boundaries.

## Procedure
1. Identify feature definitions, entity keys, event times and publication versions used by training and serving. Distinguish when a feature became true from when it arrived in the feature platform.
2. Construct point-in-time training joins that exclude values unavailable at the prediction moment. Include late corrections, missing entities and defaulted values; using the newest stored value can leak future information into historical training rows.
3. Compare offline calculations with online values for a fixed set of entity/time examples. Separate legitimate freshness lag from inconsistent transformations, encoding differences and mismatched definition versions.
4. Test a feature rollout and rollback with both stores in the declared compatibility window. Record stale or unavailable serving values explicitly rather than silently substituting a training-time aggregate. Report untested streaming or cache layers as remaining consistency gaps.

## Acceptance
- Historical joins use only features available at the declared prediction time.
- Offline and online fixtures agree under matched feature versions, with freshness gaps and defaults visible.

## Provenance
Record source snapshots, transformation versions and observed reconciliation evidence. Unexecuted paths remain UNKNOWN; design references identify inventory metadata only, not copied instructions or empirical effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
