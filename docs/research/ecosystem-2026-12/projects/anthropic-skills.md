# anthropic-skills: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://github.com/anthropics/skills](https://github.com/anthropics/skills). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0): `c82f95bc9d46711013adb11f692bcd915f559ce0`, branch `main`, observed `2026-12-13T08:32:40.860905+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-04T17:29:03Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `unavailable` (non-authoritative; see licensing below). Selected files: **11** of **469** enumerated blob paths. README evidence: `E-anthropic-skills-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Public SKILL.md bundles combine task instructions, scripts and references; sampled skill-creator evaluation script is executable support tooling, not a host runtime.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Skill text is untrusted input and scripts may access files/processes. Loading a skill must not change host permissions.

## Context, memory and agents

Progressive task guidance and optional references reduce initial prompt loading; no measured token saving or compliance guarantee.

Skill files are reusable knowledge, not persistent conversation memory.

Host chooses when to activate a skill; bundles do not themselves implement a multi-agent scheduler.

## Installation, updates, requirements and dependencies

README documents plugin/skill installation; no plugin was installed or activated during research.

Per-skill Python/tool dependencies and host capabilities. Third-party notices include FFmpeg GPLv3 and other licenses.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-011 | D | [`README.md:6`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/README.md#L6) | Instruction/scripts/resource bundle format documented. |
| CAP-050 | I | [`skills/skill-creator/scripts/run_eval.py:22`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/scripts/run_eval.py#L22) | Skill evaluation support script; no case/model execution. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Sampled skills Apache-2.0; no blanket repository-wide license conclusion. Bundled tools/notices may impose additional obligations.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Current sampled PDF/frontend-design/MCP-builder/skill-creator license files are Apache-2.0; older descriptions of special document licenses must not be mixed into this snapshot. All other bundles remain separately reviewable.

Consider portable skill manifests, explicit executable permissions and evaluation fixtures that measure task success.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/README.md#L1) — `E-anthropic-skills-001`; documentation/procedure.
- [`THIRD_PARTY_NOTICES.md`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/THIRD_PARTY_NOTICES.md#L1) — `E-anthropic-skills-002`; documentation/procedure.
- [`skills/frontend-design/LICENSE.txt`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/frontend-design/LICENSE.txt#L1) — `E-anthropic-skills-003`; license/notice declaration.
- [`skills/frontend-design/SKILL.md`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/frontend-design/SKILL.md#L1) — `E-anthropic-skills-004`; documentation/procedure.
- [`skills/mcp-builder/LICENSE.txt`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/mcp-builder/LICENSE.txt#L1) — `E-anthropic-skills-005`; license/notice declaration.
- [`skills/skill-creator/scripts/run_eval.py`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/scripts/run_eval.py#L1) — `E-anthropic-skills-006`; implementation.
- [`skills/pdf/LICENSE.txt`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/pdf/LICENSE.txt#L1) — `E-anthropic-skills-007`; license/notice declaration.
- [`skills/pdf/SKILL.md`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/pdf/SKILL.md#L1) — `E-anthropic-skills-008`; documentation/procedure.
- [`skills/skill-creator/LICENSE.txt`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/LICENSE.txt#L1) — `E-anthropic-skills-009`; license/notice declaration.
- [`skills/skill-creator/SKILL.md`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/SKILL.md#L1) — `E-anthropic-skills-010`; documentation/procedure.
- [`skills/mcp-builder/SKILL.md`](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/mcp-builder/SKILL.md#L1) — `E-anthropic-skills-011`; documentation/procedure.
