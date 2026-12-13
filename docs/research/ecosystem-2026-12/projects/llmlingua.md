# llmlingua: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://github.com/microsoft/LLMLingua](https://github.com/microsoft/LLMLingua). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [microsoft/LLMLingua](https://github.com/microsoft/LLMLingua/tree/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8): `2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8`, branch `main`, observed `2026-12-13T08:32:42.912807+00:00`. Archived flag: `False`; last pushed metadata: `2026-11-30T16:45:51Z`. GitHub latest-release metadata: `v0.2.2`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **10** of **74** enumerated blob paths. README evidence: `E-llmlingua-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Python prompt-compression library scores/selects tokens with model-backed compressors and structured compression options.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Compression can discard safety-critical instructions or provenance; document/model text remains untrusted. Model files/downloads are separate trust inputs.

## Context, memory and agents

PromptCompressor implements learned/lossy context compression. Target token ratios and reported savings do not establish retained task correctness.

Compression is not persistent memory; original context must remain recoverable outside compressed output.

No agent runtime; callable specialist transformation.

## Installation, updates, requirements and dependencies

Python package plus model/tokenizer requirements; optional GPU/model memory requirements vary. No model weights downloaded.

Torch/transformers/tokenizers and chosen compression-model weights; setup.py registers requirements.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`tests/test_llmlingua.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/tests/test_llmlingua.py#L1) — `E-llmlingua-007`, test source; NOT_RUN.
- [`tests/test_llmlingua2.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/tests/test_llmlingua2.py#L1) — `E-llmlingua-008`, test source; NOT_RUN.
- [`tests/test_longllmlingua.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/tests/test_longllmlingua.py#L1) — `E-llmlingua-009`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-029 | I | [`llmlingua/prompt_compressor.py:69`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/llmlingua/prompt_compressor.py#L69) | Model-based lossy prompt compression. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT code observed. Compression model weights and evaluation data need separate licensing.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Test examples require models; no performance, accuracy or token saving was reproduced. Old release freshness is not proof of abandonment.

Consider optional compression behind retained-fact and task-success regression gates, with a lossless original evidence store.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/LICENSE#L1) — `E-llmlingua-001`; license/notice declaration.
- [`README.md`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/README.md#L1) — `E-llmlingua-002`; documentation/procedure.
- [`pyproject.toml`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/pyproject.toml#L1) — `E-llmlingua-003`; manifest/build configuration.
- [`llmlingua/prompt_compressor.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/llmlingua/prompt_compressor.py#L1) — `E-llmlingua-004`; implementation.
- [`setup.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/setup.py#L1) — `E-llmlingua-005`; manifest/build configuration.
- [`DOCUMENT.md`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/DOCUMENT.md#L1) — `E-llmlingua-006`; documentation/procedure.
- [`tests/test_llmlingua.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/tests/test_llmlingua.py#L1) — `E-llmlingua-007`; test source; NOT_RUN.
- [`tests/test_llmlingua2.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/tests/test_llmlingua2.py#L1) — `E-llmlingua-008`; test source; NOT_RUN.
- [`tests/test_longllmlingua.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/tests/test_longllmlingua.py#L1) — `E-llmlingua-009`; test source; NOT_RUN.
- [`llmlingua/utils.py`](https://github.com/microsoft/LLMLingua/blob/2c6af3f84b9a8f85d6b0903ec13dbed26b7dccf8/llmlingua/utils.py#L1) — `E-llmlingua-010`; implementation.
