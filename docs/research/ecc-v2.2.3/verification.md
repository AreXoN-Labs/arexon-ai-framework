# Testing and verification analysis

## Evidence levels

Source presence/manifest declaration, test-source presence, observed execution,
and provider-reported CI are different evidence levels. None alone establishes
production behavior, semantic skill quality or comparative performance.

[Local results](verification-results.csv): 17 PASS commands/suites at `c05b2d6614f62f6db0047669aa4eefb223d478f9` on
macOS, Node v24.19.0. Eleven suites reported 151 passing test cases and zero
failures; six validators reported success without an test-case total. Source
checkout remained clean.

Validators covered agent/command/rule structure, hook schema keys, Unicode and
personal paths. Fixture-only suites covered containment, loopback Host/Origin,
eval canonicalization/envelope/capsule/receipt/replay/retrospective, gate refusal,
security and CLI contracts. No global installation, real model/service, hooks or
compute was run. Raw local logs stay excluded; digests accompany actual recorded
commands/results rather than replace proof of execution.

To reproduce a selected test, run `node <source test path>` from the pinned
checkout; the CSV lists exact commands. Review source first. Do not indiscriminately
run npm scripts: install/update/messaging/provider/packaging actions have different
side effects and authorization requirements.

## Pinned upstream CI

[Run 36937496267](https://github.com/affaan-m/ECC/actions/runs/36937496267) reported
43 successful jobs; [job register](upstream-ci-jobs.csv) preserves their URLs.
The declared matrix tests Node 18/20/22 with npm/pnpm/yarn/bun on three operating
systems (Windows bun excluded). Separate jobs cover packed install lifecycle,
components, Python lint/types/tests, coverage, lint, security and Pi core
([.github/workflows/ci.yml](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/.github/workflows/ci.yml#L18)). This is historical provider evidence, not
an independent local rerun or parity proof for every native adapter.

The [run register](upstream-runs.csv) also contains a failed
[SLSA generic generator](https://github.com/affaan-m/ECC/actions/runs/36938398892),
a cancelled supply-chain watch and skipped announcements. The release pipeline
is not uniformly PASS. Root cause/corrected attestation equivalence are NOT_RUN;
valid tag verification is a separate observation.

## Coverage and benchmark limits

[tests/run-all.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/tests/run-all.js#L14) discovers JS `tests/**/*.test.js`, not Python pytest,
Rust cargo tests, AURA or arbitrary Docker suites. Source contains 364 test/support
files and 213 Docker files; these are not executed-test or coverage totals.
The coverage script declares thresholds for scripts JS/MJS (80% lines/functions/
statements, 79% branches); declaration and successful job do not establish
per-component semantic coverage. Numeric measured coverage was not independently
recomputed/downloaded.

[scripts/ci/validate-skills.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/ci/validate-skills.js#L17) separates fatal structural checks from
frontmatter warnings and an opt-in strict mode. Valid metadata does not prove
293 correct, authorized or context-compatible prompts.

[scripts/lib/eval-harness/gate.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/eval-harness/gate.js#L3) disables candidate execution because
verified OS containment is absent. Refusal tests PASS; candidate execution is
BLOCKED by that prerequisite. [scripts/lib/eval-harness/receipt.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/eval-harness/receipt.js#L3) verifies
integrity/checkpoints and optionally signatures, not truthful model work.
[docker/context-profiles/README.md](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/docker/context-profiles/README.md#L66) limits discovery probes; they do not
prove outcomes/token savings. Metadata uses bytes/4 and leaves native/whole-scope
counts unknown ([scripts/lib/context-profiles.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profiles.js#L73)).

NOT_RUN locally: complete npm install/lint/coverage/JS suite, Python dependencies/
pytest, Rust build/tests, Docker model trials, all native lifecycle operations,
live MCP/model/remote/compute calls, comprehensive advisory/license-text resolution,
production scalability and token measurements. No comparative benchmark or
AreXoN superiority is established. These are limits, not invented upstream FAILs.

## Audit tooling validation

The original research scanners now derive paths/OIDs from HEAD's pinned tree,
not the mutable index, and verify consumed working bytes against those objects.
[Six negative checks](tool-validation.json) rejected staged mutations, unstaged
mutations and a wrong HEAD without writing output. Mutations were confined to a
disposable public-source clone; the audited checkout remained clean. Build-system
and developer dependency groups are included. Empty/nontext sources use file-level
locators rather than invalid line fragments. Reproduction equality and final
publication checks are recorded in the Stage 01 PR.
