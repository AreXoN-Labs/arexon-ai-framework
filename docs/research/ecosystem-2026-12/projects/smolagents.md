# smolagents: project assessment

Overall qualification: **PARTIAL**. Tier **C**. Supplemental source screening; no full implementation audit.

Official documentation entry: [https://huggingface.co/docs/smolagents](https://huggingface.co/docs/smolagents). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [huggingface/smolagents](https://github.com/huggingface/smolagents/tree/cc4678498680a31d22755137c40b4d62e78c2ff1): `cc4678498680a31d22755137c40b4d62e78c2ff1`, branch `main`, observed `2026-12-13T08:32:45.350130+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T17:08:56Z`. GitHub latest-release metadata: `v1.26.0`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **8** of **136** enumerated blob paths. README evidence: `E-smolagents-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python code/tool-calling agent library with local and remote executor classes; supplemental architecture screening.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Local Python executor restricts execution mechanisms but is not assumed to be a complete OS security boundary. Remote execution adds a separate service trust boundary.

## Context, memory and agents

Agent step history and code/tool observations supply context; compression fidelity unqualified.

No durable user-memory qualification in this selected screening.

MultiStepAgent/code agents compose tools and managed agents; only class-level source screening performed.

## Installation, updates, requirements and dependencies

Python >=3.10; source selected, no executor/model/container launched.

Python/model/tool libraries and optional remote sandbox services.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/test_agents.py`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/tests/test_agents.py#L1) — `E-smolagents-007`, test source; NOT_RUN.
- [`.github/workflows/tests.yml`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/.github/workflows/tests.yml#L1) — `E-smolagents-008`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-021 | I | [`src/smolagents/remote_executors.py:53`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/src/smolagents/remote_executors.py#L53) | Remote execution adapter classes; screening only. |
| CAP-023 | I | [`src/smolagents/agents.py:268`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/src/smolagents/agents.py#L268) | Code/tool agent loop; screening only. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root/source headers observed; remote providers and datasets separately licensed.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Tier C screening only; executor escape resistance, compatibility and benchmarks NOT_RUN.

Consider compact executable-step traces and replaceable remote execution adapters after threat modeling.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/LICENSE#L1) — `E-smolagents-001`; license/notice declaration.
- [`README.md`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/README.md#L1) — `E-smolagents-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/pyproject.toml#L1) — `E-smolagents-003`; manifest/build configuration.
- [`src/smolagents/agents.py`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/src/smolagents/agents.py#L1) — `E-smolagents-004`; implementation.
- [`src/smolagents/local_python_executor.py`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/src/smolagents/local_python_executor.py#L1) — `E-smolagents-005`; implementation.
- [`src/smolagents/remote_executors.py`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/src/smolagents/remote_executors.py#L1) — `E-smolagents-006`; implementation.
- [`tests/test_agents.py`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/tests/test_agents.py#L1) — `E-smolagents-007`; test source; NOT_RUN.
- [`.github/workflows/tests.yml`](https://github.com/huggingface/smolagents/blob/cc4678498680a31d22755137c40b4d62e78c2ff1/.github/workflows/tests.yml#L1) — `E-smolagents-008`; CI configuration; NOT_RUN upstream.
