# swe-bench: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://www.swebench.com/](https://www.swebench.com/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench/tree/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e): `02e7a74ffd0b707aab73d203fe87bdc7c76afc8e`, branch `main`, observed `2026-12-13T08:32:44.565046+00:00`. Archived flag: `False`; last pushed metadata: `2026-09-18T05:08:56Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **11** of **679** enumerated blob paths. README evidence: `E-swe-bench-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python benchmark harness builds/runs task containers and grades test outcomes from patch evaluation logs.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Benchmark tasks execute external repository code; container capabilities and Docker authority require isolated infrastructure. Some tasks request additional capabilities.

## Context, memory and agents

Task/problem/patch context is evaluation input, not a generic context-engineering host.

Logs/results support reproducibility, not persistent agent memory.

Evaluates submitted patches independently of which agent generated them.

## Installation, updates, requirements and dependencies

Python >=3.10 plus Docker/images/datasets; none installed or run.

Docker daemon, task repositories, datasets, images and test parsers.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/test_cli.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_cli.py#L1) — `E-swe-bench-006`, test source; NOT_RUN.
- [`tests/test_collect_cli.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_collect_cli.py#L1) — `E-swe-bench-007`, test source; NOT_RUN.
- [`tests/test_collect_issue_refs.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_collect_issue_refs.py#L1) — `E-swe-bench-008`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-034 | I | [`swebench/harness/grading.py:329`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L329) | Repository patch grading and test outcome comparison. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT harness observed. Target code, datasets and images require separate redistribution/use decisions.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No benchmark scores reproduced. Harness MIT does not clear dataset/target-repository licenses; contamination and equal model/budget conditions remain open.

Consider independent correctness grading, pinned task/container manifests and raw sanitized results with variance.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/LICENSE#L1) — `E-swe-bench-001`; license/notice declaration.
- [`README.md`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/README.md#L1) — `E-swe-bench-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/pyproject.toml#L1) — `E-swe-bench-003`; manifest/build configuration.
- [`swebench/harness/grading.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L1) — `E-swe-bench-004`; implementation.
- [`swebench/harness/run_evaluation.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/run_evaluation.py#L1) — `E-swe-bench-005`; implementation.
- [`tests/test_cli.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_cli.py#L1) — `E-swe-bench-006`; test source; NOT_RUN.
- [`tests/test_collect_cli.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_collect_cli.py#L1) — `E-swe-bench-007`; test source; NOT_RUN.
- [`tests/test_collect_issue_refs.py`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_collect_issue_refs.py#L1) — `E-swe-bench-008`; test source; NOT_RUN.
- [`docs/README.md`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/README.md#L1) — `E-swe-bench-009`; documentation/procedure.
- [`docs/api/harness.md`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/api/harness.md#L1) — `E-swe-bench-010`; documentation/procedure.
- [`docs/api/inference.md`](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/api/inference.md#L1) — `E-swe-bench-011`; documentation/procedure.
