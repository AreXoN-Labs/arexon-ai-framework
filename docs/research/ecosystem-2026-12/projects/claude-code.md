# claude-code: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded; shipped engine unavailable for open-source qualification.

Official documentation entry: [https://code.claude.com/docs/en/overview](https://code.claude.com/docs/en/overview). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [anthropics/claude-code](https://github.com/anthropics/claude-code/tree/9d2b90807dacc0062c58c8c88370d97e1bcf16c0): `9d2b90807dacc0062c58c8c88370d97e1bcf16c0`, branch `main`, observed `2026-12-13T08:32:40.119969+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-12T23:24:59Z`. GitHub latest-release metadata: `v2.1.346`. It does not version this HEAD snapshot. API license classification: `unavailable` (non-authoritative; see licensing below). Selected files: **8** of **3462** enumerated blob paths. README evidence: `E-claude-code-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Public ecosystem repository contains docs, plugin references, mods and development-container examples; public text does not grant an open-source engine license.

Primary language metadata: TypeScript. This is not an exhaustive language census.

## Security and permissions

Devcontainer firewall example and permission-related mods are visible. They do not prove the shipped engine confines tools or that its service is qualified.

## Context, memory and agents

Plugin/mod documentation is public; runtime instruction precedence and compaction internals are not qualified here.

No independent qualification of shipped-engine memory/session persistence; public mod names are insufficient evidence.

Plugin and mod ecosystem extends a proprietary coding tool. SDK/runtime parity is not inferred.

## Installation, updates, requirements and dependencies

README documents native macOS/Linux/Windows installation; npm deprecated. Installer and downloaded binary were not run.

Vendor runtime, authentication/model service and plugin dependencies; legal terms linked from LICENSE.md.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-037 | D | [`plugins/README.md:3`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/plugins/README.md#L3) | Plugin ecosystem documented; no open engine grant inferred. |
| CAP-021 | D | [`.devcontainer/init-firewall.sh:6`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/.devcontainer/init-firewall.sh#L6) | Container firewall example only; not shipped-engine confinement qualification. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

LICENSE.md reserves rights and refers to commercial terms. No code/prompt/mod reuse approved; concepts only pending independent design.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Engine qualification and free standalone redistribution are BLOCKED by absent open engine licensing/source proof in this scope.

Consider plugin contracts, explicit permissions and controlled dev environments conceptually; avoid a mandatory proprietary runtime dependency.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE.md`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/LICENSE.md#L1) — `E-claude-code-001`; license/notice declaration.
- [`README.md`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/README.md#L1) — `E-claude-code-002`; documentation/procedure.
- [`plugins/README.md`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/plugins/README.md#L1) — `E-claude-code-003`; documentation/procedure.
- [`mods/README.md`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/mods/README.md#L1) — `E-claude-code-004`; documentation/procedure.
- [`.devcontainer/devcontainer.json`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/.devcontainer/devcontainer.json#L1) — `E-claude-code-005`; implementation.
- [`.devcontainer/init-firewall.sh`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/.devcontainer/init-firewall.sh#L1) — `E-claude-code-006`; implementation.
- [`mods/sec-default/hooks/policy/permission-policy-set.ts`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/mods/sec-default/hooks/policy/permission-policy-set.ts#L1) — `E-claude-code-007`; implementation.
- [`SECURITY.md`](https://github.com/anthropics/claude-code/blob/9d2b90807dacc0062c58c8c88370d97e1bcf16c0/SECURITY.md#L1) — `E-claude-code-008`; documentation/procedure.
