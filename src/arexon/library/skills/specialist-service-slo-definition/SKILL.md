---
name: specialist-service-slo-definition
description: "Define an observable service objective with valid events, error budget and missing-data behavior."
license: MIT
---

# Service Slo Definition

## Activation
- Use when a service needs a concrete availability or latency objective.
- Do not use for choosing arbitrary uptime targets without an identified user journey.

## Procedure
1. Identify the user-visible operation, eligible event population and measurement location. Distinguish a successful HTTP response from completion of the work the user actually needs, especially for asynchronous processing.
2. Define good and bad events, latency boundaries, time window and exclusions before calculating the objective. Preserve failed, cancelled and unobserved work explicitly instead of removing difficult cases from the denominator.
3. Inspect telemetry coverage and aggregation semantics across instances. A missing scrape, sampled trace or reset counter must not become an assumption of zero errors or perfect availability.
4. Test the calculation with synthetic successes, failures, retries and missing intervals. Connect any error-budget response to an existing operational decision and state its scope; do not introduce a new global release gate without a concrete agreed risk. Report the objective as a declared target, separately from measured attainment.

## Acceptance
- Synthetic event streams produce independently calculated SLI values and missing-data coverage.
- The objective's population/window and any resulting operational decision are explicit and evidence-bound.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
