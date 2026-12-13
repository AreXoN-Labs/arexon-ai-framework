# openai-skills: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://github.com/openai/skills](https://github.com/openai/skills). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [openai/skills](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431): `49f948faa9258a0c61caceaf225e179651397431`, branch `main`, observed `2026-12-13T08:32:41.369101+00:00`. Archived flag: `False`; last pushed metadata: `2026-10-28T17:31:41Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `unavailable` (non-authoritative; see licensing below). Selected files: **10** of **783** enumerated blob paths. README evidence: `E-openai-skills-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Historical public Codex skill catalog with installer/creator and curated tasks. README now deprecates this repository and points to openai/plugins; that successor is a disclosed deferred source.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Installer retrieves external repositories and writes host skill locations; reviewing a catalog is not permission to install or execute it.

## Context, memory and agents

SKILL.md supplies task-specific instruction modules; selected installer guidance is historical and does not attest current Codex defaults.

Knowledge bundles, not runtime semantic-memory storage.

Activation is delegated to the host. Multi-agent behavior is not supplied by the catalog itself.

## Installation, updates, requirements and dependencies

Historical skill-installer documents GitHub installation and restart. Current successor installation/updates are NOT_RUN and outside this pin.

Host runtime, GitHub retrieval and per-skill tools; selected component licenses read separately.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-013 | I | [`skills/.system/skill-installer/scripts/install-skill-from-github.py:269`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-installer/scripts/install-skill-from-github.py#L269) | Historical installer retrieves bundles; catalog deprecated. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Selected installer/creator/PDF/security skill license files are evidence only for their own scope; no repository blanket reuse approval.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Deprecated catalog; do not recommend it as current default distribution or infer successor behavior. All execution remains NOT_RUN.

Consider digest-pinned installation, archive-path safety and per-bundle rights/permission manifests.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/README.md#L1) — `E-openai-skills-001`; documentation/procedure.
- [`skills/.system/skill-installer/LICENSE.txt`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-installer/LICENSE.txt#L1) — `E-openai-skills-002`; license/notice declaration.
- [`skills/.system/skill-installer/SKILL.md`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-installer/SKILL.md#L1) — `E-openai-skills-003`; documentation/procedure.
- [`skills/.system/skill-installer/scripts/install-skill-from-github.py`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-installer/scripts/install-skill-from-github.py#L1) — `E-openai-skills-004`; implementation.
- [`skills/.curated/pdf/SKILL.md`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/pdf/SKILL.md#L1) — `E-openai-skills-005`; documentation/procedure.
- [`skills/.curated/security-best-practices/SKILL.md`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-best-practices/SKILL.md#L1) — `E-openai-skills-006`; documentation/procedure.
- [`skills/.system/skill-creator/SKILL.md`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-creator/SKILL.md#L1) — `E-openai-skills-007`; documentation/procedure.
- [`skills/.system/skill-creator/LICENSE.txt`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-creator/LICENSE.txt#L1) — `E-openai-skills-008`; license/notice declaration.
- [`skills/.curated/pdf/LICENSE.txt`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/pdf/LICENSE.txt#L1) — `E-openai-skills-009`; license/notice declaration.
- [`skills/.curated/security-best-practices/LICENSE.txt`](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-best-practices/LICENSE.txt#L1) — `E-openai-skills-010`; license/notice declaration.
