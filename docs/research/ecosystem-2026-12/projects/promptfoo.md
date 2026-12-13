# promptfoo: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://www.promptfoo.dev/docs/](https://www.promptfoo.dev/docs/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo/tree/b6605ddad940b7768fcfae9a18258ca550fbaf2a): `b6605ddad940b7768fcfae9a18258ca550fbaf2a`, branch `main`, observed `2026-12-13T08:32:44.672784+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T07:40:21Z`. GitHub latest-release metadata: `0.128.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **10** of **5859** enumerated blob paths. README evidence: `E-promptfoo-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

TypeScript evaluator pipeline separates providers, assertions, progress/export and red-team generation.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Custom provider/assertion code and red-team attacks must run only with authorization in isolation; exported results need secret redaction.

## Context, memory and agents

Evaluation cases parameterize prompts/context rather than managing a developer session.

Result/dataset persistence is evaluation evidence, not agent memory.

External agents/providers are systems under test; not a replacement orchestration runtime.

## Installation, updates, requirements and dependencies

Node package/CLI manifest; evaluator configuration and tests inspected, no provider/attack run.

Provider SDKs, assertion libraries, databases/export formats and optional commercial services.

## Testing and verification

Selected test source files: **3**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`test/evaluator.progress.test.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator.progress.test.ts#L1) — `E-promptfoo-006`, test source; NOT_RUN.
- [`test/evaluator.sigint.test.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator.sigint.test.ts#L1) — `E-promptfoo-007`, test source; NOT_RUN.
- [`test/evaluator/assertions.test.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator/assertions.test.ts#L1) — `E-promptfoo-008`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-033 | I | [`src/evaluator/index.ts:3`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/src/evaluator/index.ts#L3) | Provider/case evaluation engine. |
| CAP-045 | T | [`test/evaluator.sigint.test.ts:100`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator.sigint.test.ts#L100) | Test source asserts redaction during interrupted JSONL export; not executed. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

MIT root/package observed. Datasets, plugins, hosted services and external providers retain separate terms.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No efficacy or security score reproduced; existence of an assertion or attack is not proof of complete coverage.

Consider provider-neutral test cases, deterministic assertions, cancellation-safe sanitized exports and cost-aware comparisons.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/LICENSE#L1) — `E-promptfoo-001`; license/notice declaration.
- [`README.md`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/README.md#L1) — `E-promptfoo-002`; documentation/procedure.
- [`package.json`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/package.json#L1) — `E-promptfoo-003`; manifest/build configuration.
- [`src/redteam/index.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/src/redteam/index.ts#L1) — `E-promptfoo-004`; implementation.
- [`src/assertions/index.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/src/assertions/index.ts#L1) — `E-promptfoo-005`; implementation.
- [`test/evaluator.progress.test.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator.progress.test.ts#L1) — `E-promptfoo-006`; test source; NOT_RUN.
- [`test/evaluator.sigint.test.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator.sigint.test.ts#L1) — `E-promptfoo-007`; test source; NOT_RUN.
- [`test/evaluator/assertions.test.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/test/evaluator/assertions.test.ts#L1) — `E-promptfoo-008`; test source; NOT_RUN.
- [`docs/architecture/evaluator-runtime.md`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/docs/architecture/evaluator-runtime.md#L1) — `E-promptfoo-009`; documentation/procedure.
- [`src/evaluator/index.ts`](https://github.com/promptfoo/promptfoo/blob/b6605ddad940b7768fcfae9a18258ca550fbaf2a/src/evaluator/index.ts#L1) — `E-promptfoo-010`; implementation.
