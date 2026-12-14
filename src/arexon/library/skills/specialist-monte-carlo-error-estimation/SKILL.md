---
name: specialist-monte-carlo-error-estimation
description: "Estimate simulation error with reproducible sampling and honest intervals."
license: MIT
---

# Estimate simulation error with reproducible sampling and honest intervals.

## Activation

Use when a Monte Carlo estimate needs precision or reproducibility assessment. Do not use for calling a fixed random seed evidence that an estimator is unbiased. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the target expectation, sampling distribution and estimator. Separate simulation variance from uncertainty in the model inputs or assumptions before selecting a precision measure.

2. Record the available generator, seed and stream allocation. Avoid reusing correlated random streams across supposedly independent replicates or changing the seed until an attractive result appears.

3. Use independent batches or a justified variance estimator and inspect rare-event or heavy-tail behavior. A familiar standard-error formula may be unreliable when its assumptions are not satisfied.

4. Compare with a small analytic case and report sample count, observed interval and stopping criterion. Include computational cost and unresolved model error; increasing samples does not correct a systematically wrong simulation model.

## Acceptance

- Reproducible runs recover the defined estimator and justified precision measure.
- Sampling error is separated from bias and model uncertainty.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
