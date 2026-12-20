---
name: rule-measurement-unit-separation
description: "Keep measured quantities, estimates and units distinct."
license: MIT
---

# Keep measured quantities, estimates and units distinct.

## Activation

Apply when performance or product observations are compared or aggregated. Do not apply to treating smaller context bytes as proven token or cost savings. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Define each metric's unit, scope and observation source before combining it with another. Distinguish elapsed wall time from summed child durations and bytes from provider-reported token counters.

2. Keep unavailable values unknown rather than replacing them with zero. Label estimates explicitly and do not mix them into measured totals without a separate explanatory calculation.

3. Inspect whether cache or reasoning counters are subsets of other counters under the actual provider definition. Avoid double counting parent and child observations or cumulative snapshots across resets.

4. Compare equivalent workloads and report preparation overhead with the main task cost. Preserve raw provenance and uncertainty so a favorable summary cannot conceal omitted attempts or incomplete usage reporting.

## Acceptance

- Reported totals use compatible units and non-overlapping scopes.
- Unavailable and estimated quantities cannot masquerade as direct observations.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
