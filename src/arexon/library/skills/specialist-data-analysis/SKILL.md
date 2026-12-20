---
name: specialist-data-analysis
description: "Analyze a supplied dataset with traceable definitions, uncertainty and reproducible calculations."
---

# Data analysis

- Scope: The supplied dataset and decision question; preserve the distinction between recorded observations and inferred explanations.

1. Define the unit of analysis, population, time range and outcome before calculating. Inspect missingness, duplicate records, units and selection mechanisms that could change the denominator.
2. Build the smallest reproducible transformation from input to result. Preserve source identifiers and explain joins, exclusions and aggregation. Do not silently fill unavailable values with zero or combine incompatible time zones and currencies.
3. Check the result using an independent total, boundary case or alternate calculation. Explore sensitivity to material assumptions; separate an exploratory pattern from a preregistered hypothesis test or a causal claim.
4. Present the quantities needed for the decision, including uncertainty and relevant limitations. Use charts only when they clarify the relationship, and keep exported values consistent with the underlying calculation.

Return the source/version, method, results and unresolved data-quality issues. If a missing field prevents the requested conclusion, state what remains supportable instead of inventing a substitute.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
