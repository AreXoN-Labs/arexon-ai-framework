# agent-skills-standard: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://agentskills.io/](https://agentskills.io/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [agentskills/agentskills](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e): `83021e2be457a9b6679148719c1f6074f0ad975e`, branch `main`, observed `2026-12-13T08:32:41.352627+00:00`. Archived flag: `False`; last pushed metadata: `2026-11-04T19:47:27Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **10** of **142** enumerated blob paths. README evidence: `E-agent-skills-standard-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Agent Skills format specification plus Python reference parser/validator/CLI; a standard/reference tool, not a full agent host.

Primary language metadata: Python. This is not an exhaustive language census.

## Security and permissions

Frontmatter validation constrains metadata shape, not malicious natural-language instructions or script execution. allowed-tools is experimental metadata, not host authorization.

## Context, memory and agents

Filesystem bundle structure and concise discovery metadata support staged instruction loading.

No persistent memory system is implied by a skill bundle.

Hosts implement discovery and activation; cross-host behavior must be qualified separately.

## Installation, updates, requirements and dependencies

Reference Python package requires >=3.11. Source specification and validator are pinned together; no package installed.

Parser/validation Python dependencies; any host or skill has separate requirements.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-011 | S | [`docs/specification.mdx:32`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/docs/specification.mdx#L32) | Portable bundle metadata contract; allowed-tools is not host authorization. |
| CAP-012 | I | [`skills-ref/src/skills_ref/validator.py:118`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/validator.py#L118) | Reference metadata validator. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root/reference manifest observed. Imported individual skills retain their own licenses.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Conformance to metadata cannot prove task quality, safety, enforcement or permission equivalence.

Consider format compatibility with an AreXoN validation and provenance layer rather than inventing a parallel incompatible bundle.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/LICENSE#L1) — `E-agent-skills-standard-001`; license/notice declaration.
- [`README.md`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/README.md#L1) — `E-agent-skills-standard-002`; documentation/procedure.
- [`package.json`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/package.json#L1) — `E-agent-skills-standard-003`; manifest/build configuration.
- [`docs/specification.mdx`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/docs/specification.mdx#L1) — `E-agent-skills-standard-004`; documentation/procedure.
- [`skills-ref/pyproject.toml`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/pyproject.toml#L1) — `E-agent-skills-standard-005`; manifest/build configuration.
- [`skills-ref/src/skills_ref/__init__.py`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/__init__.py#L1) — `E-agent-skills-standard-006`; implementation.
- [`skills-ref/src/skills_ref/cli.py`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/cli.py#L1) — `E-agent-skills-standard-007`; implementation.
- [`skills-ref/src/skills_ref/errors.py`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/errors.py#L1) — `E-agent-skills-standard-008`; implementation.
- [`skills-ref/src/skills_ref/parser.py`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/parser.py#L1) — `E-agent-skills-standard-009`; implementation.
- [`skills-ref/src/skills_ref/validator.py`](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/validator.py#L1) — `E-agent-skills-standard-010`; implementation.
