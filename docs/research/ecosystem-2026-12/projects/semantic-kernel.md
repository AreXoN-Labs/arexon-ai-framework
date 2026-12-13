# semantic-kernel: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://learn.microsoft.com/en-us/semantic-kernel/](https://learn.microsoft.com/en-us/semantic-kernel/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [microsoft/semantic-kernel](https://github.com/microsoft/semantic-kernel/tree/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8): `6a592c298bfb1d6ea46e9ad485bc53ac874c83b8`, branch `main`, observed `2026-12-13T08:32:38.817729+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T22:48:49Z`. GitHub latest-release metadata: `python-1.48.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **10** of **4836** enumerated blob paths. README evidence: `E-semantic-kernel-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Multi-language SDK composes Kernel services, functions, filters and agent orchestration; this slice focuses on Python.

Primary language metadata: C#. This is not an exhaustive language census.

## Security and permissions

Function invocation and provider plugins execute application code. Host authentication/filter policy must be supplied.

## Context, memory and agents

Kernel invocation and prompt/function composition make application context explicit; no native instruction-discovery parity is claimed.

Vector/memory integrations are documented; persistence adapters were not qualified in this source slice.

OrchestrationHandoffs defines directed specialist transfers; errors are covered by selected strategy test sources.

## Installation, updates, requirements and dependencies

Python manifest >=3.11; README also lists .NET/Java requirements and recommends Microsoft Agent Framework successor.

Provider SDKs, Pydantic, optional vector stores and language-specific packages.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_selection_strategy.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_selection_strategy.py#L1) — `E-semantic-kernel-007`, test source; NOT_RUN.
- [`python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_termination_strategy.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_termination_strategy.py#L1) — `E-semantic-kernel-008`, test source; NOT_RUN.
- [`python/tests/unit/functions/test_kernel_arguments.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/tests/unit/functions/test_kernel_arguments.py#L1) — `E-semantic-kernel-009`, test source; NOT_RUN.
- [`.github/workflows/python-test-coverage-report.yml`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/.github/workflows/python-test-coverage-report.yml#L1) — `E-semantic-kernel-010`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-023 | I | [`python/semantic_kernel/agents/orchestration/handoffs.py:53`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/semantic_kernel/agents/orchestration/handoffs.py#L53) | Directed handoff definitions exist. |
| CAP-006 | I | [`python/semantic_kernel/functions/kernel_function.py:79`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/semantic_kernel/functions/kernel_function.py#L79) | Kernel function contract supports plugin invocation. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root/Python declaration observed; independently check each connector and hosted service.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Documentary succession is distinct from archived=false. .NET/Java runtime and migration behavior are NOT_RUN.

Consider function/plugin abstraction and explicit handoff graph as migration/reference patterns.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/LICENSE#L1) — `E-semantic-kernel-001`; license/notice declaration.
- [`README.md`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/README.md#L1) — `E-semantic-kernel-002`; documentation/procedure.
- [`python/pyproject.toml`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/pyproject.toml#L1) — `E-semantic-kernel-003`; manifest/build configuration.
- [`python/semantic_kernel/kernel.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/semantic_kernel/kernel.py#L1) — `E-semantic-kernel-004`; implementation.
- [`python/semantic_kernel/agents/orchestration/handoffs.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/semantic_kernel/agents/orchestration/handoffs.py#L1) — `E-semantic-kernel-005`; implementation.
- [`python/semantic_kernel/functions/kernel_function.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/semantic_kernel/functions/kernel_function.py#L1) — `E-semantic-kernel-006`; implementation.
- [`python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_selection_strategy.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_selection_strategy.py#L1) — `E-semantic-kernel-007`; test source; NOT_RUN.
- [`python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_termination_strategy.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/tests/unit/agents/test_group_chat_strategies/test_kernel_function_termination_strategy.py#L1) — `E-semantic-kernel-008`; test source; NOT_RUN.
- [`python/tests/unit/functions/test_kernel_arguments.py`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/python/tests/unit/functions/test_kernel_arguments.py#L1) — `E-semantic-kernel-009`; test source; NOT_RUN.
- [`.github/workflows/python-test-coverage-report.yml`](https://github.com/microsoft/semantic-kernel/blob/6a592c298bfb1d6ea46e9ad485bc53ac874c83b8/.github/workflows/python-test-coverage-report.yml#L1) — `E-semantic-kernel-010`; CI configuration; NOT_RUN upstream.
