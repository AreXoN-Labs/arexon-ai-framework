# Stage 01 — Comprehensive ECC Audit

> Acceptance update: the owner accepted the confirmed scope and authorized PR #3.
> It was merged without changing the accepted head; see [closure](stage-01-acceptance.md).
> Historical pending-work/stop statements below describe the pre-acceptance snapshot.
> Stage 01 qualification remains PARTIAL; Stage 02 was subsequently authorized.

Status: **PARTIAL** — reproducible broad static research baseline prepared for
owner acceptance; no complete semantic/runtime/rights-chain qualification claimed.
Stage 00 accepted revision `0dab33c` was merged as `460dfc1` with all post-merge CI PASS;
see [acceptance closure](stage-00-acceptance.md).

ECC source: [affaan-m/ECC](https://github.com/affaan-m/ECC), latest stable observed
v2.2.3, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`. Every behavioral locator refers to this pin.

| Measure | Observed scope |
| --- | --- |
| Files | 4212 tracked paths, 57707540 bytes; full blob/hash/size accounting |
| Component/source units | 1665; not 1665 manually executed components |
| Functional ledger |1644 multi-level artifact/dispatch/manifest/gap records; not independent nonoverlapping product features |
| Root canonical packs | 293 skills, 68 agents, 94 commands, 122 rule files |
| Further surfaces | 25 Node CLI entries, 72 Rust CLI variants, 18 Python CLI entries, 35 MCP definitions, 25 hook registrations, 21 nested hook actions |
| Decisions | KEEP 726; IMPROVE 910; REPLACE 3; REMOVE 1; ADD 4 — all provisional |
| Local execution |17 PASS commands/suites;151 reported passing test cases in 11 suites, six validators without case count |
| Upstream CI | 43 successful jobs for exact pin; separate SLSA workflow FAIL preserved |
| Audit-tool negative checks |Six PASS refusal cases; source checkout remained clean |
| Independent review |Structural PASS; three P2 findings resolved; semantic/runtime/rights PARTIAL |

[Research overview](../research/ecc-v2.2.3/README.md) links source provenance,
complete file/component inventories, architecture/integrations, functional matrix,
security/licensing, testing/verification, strengths/opportunities, evidence register,
completeness report and independent review. Counts by every category are in the
machine-readable summary and completeness table. [Checkpoint](stage-01-checkpoint.md).

Main limits: prompt policies do not grant permissions; hook failures are not
uniformly fail-closed; metadata tokens are estimates; eval candidate execution is
intentionally disabled without verified OS containment. Eight canonical skills
declare Apache-2.0 despite root MIT. External services/models, undeclared dependency
license metadata and complete rights chains remain unresolved. No parity or
superiority benchmark is asserted.

Publication: separate research branch/PR, no direct-main write. Before push, inspect
all outgoing content including large CSVs, source attribution and newly reachable
history. Final local/remote SHA, three AreXoN CI checks and closure review are
recorded in the PR verification section after publication; upstream ECC CI and
selected local source tests are distinct evidence scopes.

Tools/skills: Git, authenticated GitHub CLI/API, Python stdlib research tools,
Node selected tests, primary web sources and independent AI review;
research-first, efficient execution and code-review procedures. Private source
reports/installations are excluded. No new runtime dependency or ECC implementation
source was added. The research scanners are audit tooling, not framework modules.

Stop here for owner acceptance. Stage 02 and implementation are not authorized.
