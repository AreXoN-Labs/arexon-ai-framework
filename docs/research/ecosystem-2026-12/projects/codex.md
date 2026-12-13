# codex: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://developers.openai.com/codex/](https://developers.openai.com/codex/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [openai/codex](https://github.com/openai/codex/tree/405de5bd73a459e005c330a20a3fee576d0ad1bc): `405de5bd73a459e005c330a20a3fee576d0ad1bc`, branch `main`, observed `2026-12-13T08:41:02.544288+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T08:28:10Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `Apache-2.0` (non-authoritative; see licensing below). Selected files: **17** of **11181** enumerated blob paths. README evidence: `E-codex-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Rust workspace provides native CLI/core, app-server protocols, configuration, extensions and skills. The app-server exposes a client-facing control boundary distinct from the OpenAI Agents SDK.

Primary language metadata: Rust. This is not an exhaustive language census.

## Security and permissions

Exec policy and sandboxing modules distinguish approval decisions from OS-specific enforcement. Approval tests exist. Effective configuration, platform policies and client transport all affect authority.

## Context, memory and agents

agents_md and skills discovery are explicit source modules; compaction and retained context are separate lifecycle mechanisms. This static source review does not attest the effective configuration of the auditing host session.

Rollout and compaction code represent session persistence/reconstruction. Crash durability, concurrent editing and replaying external side effects remain untested.

App-server and CLI share core execution interfaces. The full multi-agent and extension ecosystem is not covered by the selected files.

## Installation, updates, requirements and dependencies

README installation and Rust workspace manifest are pinned; published native artifacts, app packaging, upgrades and all supported OS variants were not executed.

Rust workspace crates, provider endpoints and OS-specific sandbox/process facilities; model access and optional connectors are separate dependencies.

## Testing and verification

Selected test source files: **5**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`codex-rs/core/tests/suite/approvals.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/tests/suite/approvals.rs#L1) — `E-codex-009`, test source; NOT_RUN.
- [`codex-rs/core/src/compact_tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/compact_tests.rs#L1) — `E-codex-011`, test source; NOT_RUN.
- [`codex-rs/core/src/exec_policy_tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/exec_policy_tests.rs#L1) — `E-codex-012`, test source; NOT_RUN.
- [`codex-rs/core/src/agents_md_tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/agents_md_tests.rs#L1) — `E-codex-014`, test source; NOT_RUN.
- [`codex-rs/codex-home/src/instructions/tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/codex-home/src/instructions/tests.rs#L1) — `E-codex-017`, test source; NOT_RUN.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-019 | I | [`codex-rs/core/src/exec_policy.rs:16`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/exec_policy.rs#L16) | Execution policy module is separate from sandbox module. |
| CAP-021 | I | [`codex-rs/core/src/sandboxing/mod.rs:16`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/sandboxing/mod.rs#L16) | Native OS sandbox execution boundaries are represented; host qualification NOT_RUN. |
| CAP-010 | I | [`codex-rs/codex-home/src/instructions/mod.rs:12`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/codex-home/src/instructions/mod.rs#L12) | Instruction discovery source exists; effective auditing-session settings not attested. |
| CAP-025 | I | [`codex-rs/core/src/rollout.rs:2`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/rollout.rs#L2) | Rollout persistence/reconstruction module exists. |
| CAP-028 | I | [`codex-rs/core/src/compact.rs:11`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/compact.rs#L11) | Compaction lifecycle module exists. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Apache-2.0 root and NOTICE observed; component and artifact notices require separate verification before any reuse.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No claim of native-session parameter attestation, sandbox qualification or code-execution correctness. The assessment is independent public source research and does not import local host instructions.

Consider traceable instruction discovery, explicit approval/OS-policy separation and a stable app-server protocol usable by multiple clients.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/README.md#L1) — `E-codex-001`; documentation/procedure.
- [`LICENSE`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/LICENSE#L1) — `E-codex-002`; license/notice declaration.
- [`NOTICE`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/NOTICE#L1) — `E-codex-003`; license/notice declaration.
- [`codex-rs/Cargo.toml`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/Cargo.toml#L1) — `E-codex-004`; manifest/build configuration.
- [`codex-rs/core/src/compact.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/compact.rs#L1) — `E-codex-005`; implementation.
- [`codex-rs/core/src/sandboxing/mod.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/sandboxing/mod.rs#L1) — `E-codex-006`; implementation.
- [`codex-rs/core/src/exec_policy.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/exec_policy.rs#L1) — `E-codex-007`; implementation.
- [`codex-rs/app-server/README.md`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/app-server/README.md#L1) — `E-codex-008`; documentation/procedure.
- [`codex-rs/core/tests/suite/approvals.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/tests/suite/approvals.rs#L1) — `E-codex-009`; test source; NOT_RUN.
- [`codex-rs/core/src/rollout.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/rollout.rs#L1) — `E-codex-010`; implementation.
- [`codex-rs/core/src/compact_tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/compact_tests.rs#L1) — `E-codex-011`; test source; NOT_RUN.
- [`codex-rs/core/src/exec_policy_tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/exec_policy_tests.rs#L1) — `E-codex-012`; test source; NOT_RUN.
- [`codex-rs/core/src/agents_md.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/agents_md.rs#L1) — `E-codex-013`; implementation.
- [`codex-rs/core/src/agents_md_tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/core/src/agents_md_tests.rs#L1) — `E-codex-014`; test source; NOT_RUN.
- [`codex-rs/ext/skills/src/loader/discovery.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/ext/skills/src/loader/discovery.rs#L1) — `E-codex-015`; implementation.
- [`codex-rs/codex-home/src/instructions/mod.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/codex-home/src/instructions/mod.rs#L1) — `E-codex-016`; implementation.
- [`codex-rs/codex-home/src/instructions/tests.rs`](https://github.com/openai/codex/blob/405de5bd73a459e005c330a20a3fee576d0ad1bc/codex-rs/codex-home/src/instructions/tests.rs#L1) — `E-codex-017`; test source; NOT_RUN.
