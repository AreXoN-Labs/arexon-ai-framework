---
name: procedure-provider-adapter-conformance
description: "Check a model-provider adapter without inventing transport or usage evidence."
license: MIT
---

# Check a model-provider adapter without inventing transport or usage evidence.

## Activation

Use when an existing provider seam changes models, structured replies or counters. Exclude installing a new model service or requiring additional paid API calls. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Identify the actual provider protocol, available model metadata and supported host registration seam. Keep model IDs as observed data rather than hardcoding one model generation into domain architecture.

2. Exercise request construction, structured reply validation and cancellation with registered owned fixtures. Label these fixture paths explicitly; they do not prove an external provider accepted a request.

3. Where an authorized real integration is available, check one bounded representative call through that integration. Preserve native token-counter definitions, attempt identity and partial output instead of replacing missing counters with estimates.

4. Compare errors, unsupported capabilities and model discovery behavior with the declared contract. Report fixture and real-provider evidence separately and retain unavailable network, credentials or billing scope as a dependent limitation.

## Acceptance

- The adapter preserves supported model identities and honest failure states.
- Fixture replies and estimates cannot be mislabeled as actual provider execution or usage.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
