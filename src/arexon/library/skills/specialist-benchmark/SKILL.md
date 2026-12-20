---
name: specialist-benchmark
description: "Prepare or run a controlled comparison with identical requirements, explicit failures and measured counters."
---

# Benchmark design

- Scope: The claimed comparison and task population; a synthetic component benchmark does not establish end-user superiority.

1. Freeze configurations, tasks, evaluation criteria and repetitions before inspecting outcomes. Match model, reasoning level, tools, initial state and required instructions wherever the comparison depends on them.
2. Define the full cost boundary, including preparation, selection, failed attempts, retries and child work. Record measured counters with their provenance; do not add cached or reasoning subsets twice.
3. Preserve all attempted, blocked and failed trials. Grade task quality using observable outputs rather than a participant's own success statement. Keep calibration or tuning cases separate from the held-out comparison.
4. Report distributions and uncertainty appropriate to the sample. Explain unmatched conditions and unavailable usage instead of substituting simulated values. A reduction in context bytes is not a measured token saving.

Deliver the reproducible plan or actual raw results with limits. If a configuration cannot run legitimately, label the affected comparison unavailable and continue independent development without manufacturing a ranking.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
