# dspy: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://dspy.ai/](https://dspy.ai/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy/tree/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a): `c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a`, branch `main`, observed `2026-12-13T08:32:39.118275+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T14:07:38Z`. GitHub latest-release metadata: `3.5.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **8** of **756** enumerated blob paths. README evidence: `E-dspy-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python declarative LM programming library separates signatures/predictors, model clients, evaluation and prompt optimizers.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Predict state sanitization rejects unsafe client state by default; serialization, custom metrics and arbitrary Python remain trust boundaries.

## Context, memory and agents

Optimizer changes prompts/examples and model calls, rather than being a generic conversation compactor.

Optimizer/program state is distinct from long-term agent memory; durable user-memory management is not qualified.

Composable modules and predictors; not a coding host or default permission manager.

## Installation, updates, requirements and dependencies

pip package; Python >=3.10,<3.16 manifest with narrower optional dependencies. No optimization/training run.

LM clients, evaluation metrics, optional Optuna and model/provider libraries; vendored metadata has own provenance/license entries.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/evaluate/test_evaluate.py`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/tests/evaluate/test_evaluate.py#L1) — `E-dspy-007`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-035 | I | [`dspy/teleprompt/mipro_optimizer_v2.py:60`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/dspy/teleprompt/mipro_optimizer_v2.py#L60) | Optimizer selects prompts/examples using evaluated candidates. |
| CAP-033 | I | [`dspy/evaluate/evaluate.py:64`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/dspy/evaluate/evaluate.py#L64) | Metric evaluation harness. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root observed; vendored metadata and model/dataset rights need item-level checks.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Optimization can spend substantial inference and overfit evaluation data. No quality/savings result reproduced.

Consider train/dev/test separation and evidence-backed prompt selection with cost accounting.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/LICENSE#L1) — `E-dspy-001`; license/notice declaration.
- [`README.md`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/README.md#L1) — `E-dspy-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/pyproject.toml#L1) — `E-dspy-003`; manifest/build configuration.
- [`dspy/teleprompt/mipro_optimizer_v2.py`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/dspy/teleprompt/mipro_optimizer_v2.py#L1) — `E-dspy-004`; implementation.
- [`dspy/evaluate/evaluate.py`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/dspy/evaluate/evaluate.py#L1) — `E-dspy-005`; implementation.
- [`dspy/predict/predict.py`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/dspy/predict/predict.py#L1) — `E-dspy-006`; implementation.
- [`tests/evaluate/test_evaluate.py`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/tests/evaluate/test_evaluate.py#L1) — `E-dspy-007`; test source; NOT_RUN.
- [`dspy/clients/lm.py`](https://github.com/stanfordnlp/dspy/blob/c0595cfe8fe1e0f7ee8ea6730f6a2735b36e914a/dspy/clients/lm.py#L1) — `E-dspy-008`; implementation.
