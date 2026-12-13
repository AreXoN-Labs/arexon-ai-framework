# gemini-cli: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://geminicli.com/docs/](https://geminicli.com/docs/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli/tree/1ae374fd57f77d95d0860c506b7e0c235cc0e085): `1ae374fd57f77d95d0860c506b7e0c235cc0e085`, branch `main`, observed `2026-12-13T08:32:39.991643+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T05:11:36Z`. GitHub latest-release metadata: `v0.73.0`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **11** of **3081** enumerated blob paths. README evidence: `E-gemini-cli-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

TypeScript CLI/core monorepo with policy engine, sandbox launch adapters, session management and extensions.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

PolicyEngine and sandbox.ts are distinct policy/enforcement layers. Documentation describes multiple OS/container modes; effective security depends on selected mode.

## Context, memory and agents

Context/session/checkpoint documentation describes history handling; selected policy code does not qualify every compaction implementation.

Documented automatic and manual session/checkpoint restoration; persistent artifacts are not proof external side effects are reversible.

CLI agent plus tools/extensions; agent orchestration beyond sampled policy scope remains unqualified.

## Installation, updates, requirements and dependencies

Node package installation; pinned manifest is 0.75.0-nightly.20261208.g47337ee16, while separate release metadata is v0.73.0. Never mix them.

Node core, Gemini/provider services, MCP/extensions and optional platform sandbox facilities.

## Testing and verification

Selected test source files: **1**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`packages/core/src/policy/policy-engine.test.ts`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/core/src/policy/policy-engine.test.ts#L1) — `E-gemini-cli-010`, test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/.github/workflows/ci.yml#L1) — `E-gemini-cli-011`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-019 | I | [`packages/core/src/policy/policy-engine.ts:287`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/core/src/policy/policy-engine.ts#L287) | Explicit policy engine exists. |
| CAP-021 | I | [`packages/cli/src/utils/sandbox.ts:25`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/cli/src/utils/sandbox.ts#L25) | Sandbox launch/error paths exist; platform configuration not tested. |
| CAP-024 | D | [`docs/cli/checkpointing.md:11`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/docs/cli/checkpointing.md#L11) | Automatic checkpoint behavior is documented, not executed. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root/core observed; model/service and extension licenses are separate.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No login, model request, installer, Windows/macOS/Linux sandbox or checkpoint-recovery run. Source policy tests only.

Consider explicit mode-specific policy manifests and session recovery that records tool and conversation checkpoints separately.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/LICENSE#L1) — `E-gemini-cli-001`; license/notice declaration.
- [`README.md`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/README.md#L1) — `E-gemini-cli-002`; documentation/procedure.
- [`package.json`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/package.json#L1) — `E-gemini-cli-003`; manifest/build configuration.
- [`packages/core/package.json`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/core/package.json#L1) — `E-gemini-cli-004`; manifest/build configuration.
- [`packages/core/src/policy/policy-engine.ts`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/core/src/policy/policy-engine.ts#L1) — `E-gemini-cli-005`; implementation.
- [`packages/cli/src/utils/sandbox.ts`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/cli/src/utils/sandbox.ts#L1) — `E-gemini-cli-006`; implementation.
- [`docs/cli/checkpointing.md`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/docs/cli/checkpointing.md#L1) — `E-gemini-cli-007`; documentation/procedure.
- [`docs/cli/sandbox.md`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/docs/cli/sandbox.md#L1) — `E-gemini-cli-008`; documentation/procedure.
- [`docs/cli/session-management.md`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/docs/cli/session-management.md#L1) — `E-gemini-cli-009`; documentation/procedure.
- [`packages/core/src/policy/policy-engine.test.ts`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/packages/core/src/policy/policy-engine.test.ts#L1) — `E-gemini-cli-010`; test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/google-gemini/gemini-cli/blob/1ae374fd57f77d95d0860c506b7e0c235cc0e085/.github/workflows/ci.yml#L1) — `E-gemini-cli-011`; CI configuration; NOT_RUN upstream.
