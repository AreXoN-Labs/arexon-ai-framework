---
name: specialist-ml-evaluation
description: "Evaluate a model or ML change using held-out data, explicit baselines and failure-aware metrics."
---

# ML evaluation

- Scope: The stated prediction or generation task and its deployment-relevant population; model availability does not establish task quality.

1. Freeze the evaluation question, baseline and scoring rule before inspecting candidate outcomes. Separate training, tuning and held-out examples by the actual leakage boundary, including related entities or time periods where necessary.
2. Record data/model versions and the inference configuration. Define treatment of abstentions, malformed responses, missing labels and failed requests so that difficult examples do not disappear from the denominator.
3. Measure the metrics that correspond to the decision. Include subgroup or tail failures when they matter; inspect label uncertainty and compare repeated runs if outputs are stochastic. Distinguish a scoring model's judgment from independently observed correctness.
4. Report uncertainty, resource cost and relevant tradeoffs against the baseline. Token or latency claims need actual comparable counters; compressed input bytes are not measured model usage.

Deliver reproducible cases, raw sanitized outcomes and limits. Stop a claimed improvement when test leakage, changed conditions or missing mandatory examples invalidate the comparison.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
