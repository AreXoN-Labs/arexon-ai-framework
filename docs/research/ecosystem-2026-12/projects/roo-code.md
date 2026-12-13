# roo-code: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://roocodeinc.github.io/Roo-Code/](https://roocodeinc.github.io/Roo-Code/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [RooCodeInc/Roo-Code](https://github.com/RooCodeInc/Roo-Code/tree/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16): `b867ec9145750d0ae1ff7f02d35406e9bf2a0b16`, branch `main`, observed `2026-12-13T08:32:37.419895+00:00`. Archived flag: `True`; last pushed metadata: `2026-05-15T18:08:47Z`. GitHub latest-release metadata: `v3.54.0`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **16** of **3022** enumerated blob paths. README evidence: `E-roo-code-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Archived TypeScript IDE coding agent with tool groups/modes, conversation condensation and shadow-Git checkpoints.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Mode-specific tool selection and command approval exist; shadow Git environment sanitization protects checkpoint repository targeting, not arbitrary process confinement.

## Context, memory and agents

Condense converts tool-use/results into text for summarization. Fidelity and cross-model compatibility are unmeasured.

ShadowCheckpointService and per-task repositories provide file snapshots; external side effects are outside Git rollback.

Custom modes define tool groups; this is not evidence of a distributed multi-agent scheduler.

## Installation, updates, requirements and dependencies

Historical VS Code extension; README states it shut down May 15. API archived=true; no supported update path is qualified.

VS Code, TypeScript, Git/simple-git and model/MCP providers.

## Testing and verification

Selected test source files: **7**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`src/core/tools/__tests__/applyPatchTool.partial.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/__tests__/applyPatchTool.partial.spec.ts#L1) — `E-roo-code-004`, test source; NOT_RUN.
- [`src/core/tools/__tests__/executeCommand.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/__tests__/executeCommand.spec.ts#L1) — `E-roo-code-005`, test source; NOT_RUN.
- [`src/core/tools/__tests__/executeCommandTool.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/__tests__/executeCommandTool.spec.ts#L1) — `E-roo-code-006`, test source; NOT_RUN.
- [`src/services/checkpoints/__tests__/ShadowCheckpointService.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/services/checkpoints/__tests__/ShadowCheckpointService.spec.ts#L1) — `E-roo-code-009`, test source; NOT_RUN.
- [`src/core/checkpoints/__tests__/checkpoint.test.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/checkpoints/__tests__/checkpoint.test.ts#L1) — `E-roo-code-012`, test source; NOT_RUN.
- [`src/core/context/context-management/__tests__/context-error-handling.test.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/context/context-management/__tests__/context-error-handling.test.ts#L1) — `E-roo-code-013`, test source; NOT_RUN.
- [`src/core/task/__tests__/Task.dispose.test.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/task/__tests__/Task.dispose.test.ts#L1) — `E-roo-code-014`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-024 | I | [`src/services/checkpoints/ShadowCheckpointService.ts:79`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/services/checkpoints/ShadowCheckpointService.ts#L79) | Shadow Git checkpoint implementation, historical archived source. |
| CAP-028 | I | [`src/core/condense/index.ts:19`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/condense/index.ts#L19) | Tool messages converted for condensation. |
| CAP-019 | I | [`src/shared/modes.ts:28`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/shared/modes.ts#L28) | Mode tool selection is explicit; not OS enforcement. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root observed; retain notices if any future reuse is approved.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Historical reference only; absent maintenance/security fixes prevents recommending it as a new default dependency.

Consider independent file-checkpoint repositories and explicit mode/tool matrices, with a maintained replacement.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/LICENSE#L1) — `E-roo-code-001`; license/notice declaration.
- [`README.md`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/README.md#L1) — `E-roo-code-002`; documentation/procedure.
- [`package.json`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/package.json#L1) — `E-roo-code-003`; manifest/build configuration.
- [`src/core/tools/__tests__/applyPatchTool.partial.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/__tests__/applyPatchTool.partial.spec.ts#L1) — `E-roo-code-004`; test source; NOT_RUN.
- [`src/core/tools/__tests__/executeCommand.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/__tests__/executeCommand.spec.ts#L1) — `E-roo-code-005`; test source; NOT_RUN.
- [`src/core/tools/__tests__/executeCommandTool.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/__tests__/executeCommandTool.spec.ts#L1) — `E-roo-code-006`; test source; NOT_RUN.
- [`src/services/checkpoints/RepoPerTaskCheckpointService.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/services/checkpoints/RepoPerTaskCheckpointService.ts#L1) — `E-roo-code-007`; implementation.
- [`src/services/checkpoints/ShadowCheckpointService.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/services/checkpoints/ShadowCheckpointService.ts#L1) — `E-roo-code-008`; implementation.
- [`src/services/checkpoints/__tests__/ShadowCheckpointService.spec.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/services/checkpoints/__tests__/ShadowCheckpointService.spec.ts#L1) — `E-roo-code-009`; test source; NOT_RUN.
- [`src/shared/modes.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/shared/modes.ts#L1) — `E-roo-code-010`; implementation.
- [`src/core/condense/index.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/condense/index.ts#L1) — `E-roo-code-011`; implementation.
- [`src/core/checkpoints/__tests__/checkpoint.test.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/checkpoints/__tests__/checkpoint.test.ts#L1) — `E-roo-code-012`; test source; NOT_RUN.
- [`src/core/context/context-management/__tests__/context-error-handling.test.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/context/context-management/__tests__/context-error-handling.test.ts#L1) — `E-roo-code-013`; test source; NOT_RUN.
- [`src/core/task/__tests__/Task.dispose.test.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/task/__tests__/Task.dispose.test.ts#L1) — `E-roo-code-014`; test source; NOT_RUN.
- [`src/core/tools/ExecuteCommandTool.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/ExecuteCommandTool.ts#L1) — `E-roo-code-015`; implementation.
- [`src/core/tools/ApplyDiffTool.ts`](https://github.com/RooCodeInc/Roo-Code/blob/b867ec9145750d0ae1ff7f02d35406e9bf2a0b16/src/core/tools/ApplyDiffTool.ts#L1) — `E-roo-code-016`; implementation.
