# Stage 00 — Project Foundation & Qualification

Historical snapshot: the owner later accepted this proposal and PR #2 was merged.
See the [acceptance addendum](stage-00-acceptance.md) for closure and the remaining
PARTIAL/NOT_RUN limits; earlier pending-gate text below is preserved as history.


Report date: 2026-12-13 UTC. Overall status: **PARTIAL** — foundation proposal
verified within the scope below; owner acceptance and the documented broader
qualification limits remain open. Final head/CI evidence is recorded in PR #2.
This is not a software release. Stages 01–06 have not started.

## Identity and initial state

- Project/author: AreXoN AI Framework / AreXoN Labs; MIT license.
- Public upstream: [AreXoN-Labs/arexon-ai-framework](https://github.com/AreXoN-Labs/arexon-ai-framework).
- Initial local `main` and freshly fetched `origin/main`:
  `39d8ed98aa5ba677ffe45716cca0a6f82a93e32e`; divergence `0 / 0`; clean worktree.
- Local location matched the owner-designated project directory. Personal paths,
  host configuration and authentication identity are excluded from this report.
- Project-scoped commit identity: AreXoN Labs with a GitHub noreply address.
- No runtime, package manifest, framework CLI or installable release existed.

## Initial inventory and audit

All 19 tracked files were inspected: the seven root text documents (`README`,
`ROADMAP`, `CHANGELOG`, `CONTRIBUTING`, `SECURITY`, `CODE_OF_CONDUCT`, `LICENSE`),
`banner.png` (visually reviewed), Dependabot, six issue configuration/templates,
the PR template and three workflows. Git metadata and reachable history were
also inspected. No pre-existing project `AGENTS.md` or checkpoint existed.

| Requirement | Status | Observed evidence and limit |
| --- | --- | --- |
| Location and Git baseline | PASS | Correct project, clean initial state, fetched SHA and zero divergence |
| GitHub CLI authentication | PASS | Authenticated keyring session; initial sandbox network failure was not invalid credentials |
| Repository visibility/default/license | PASS | API: public, `main`, MIT; MIT text present |
| Repository permission | PASS | API reports admin, maintain, push, pull and triage; bypass still prohibited |
| Commit author configuration | PASS | Project-scoped author and noreply email; commits created successfully |
| Documents and community templates | PASS | Existing documents, six issue YAML files and PR template inspected and retained |
| Dependabot | PASS | Weekly GitHub Actions updates, limit 3; prior update PR #1 was merged |
| Actions | PASS | Three existing PR/push/manual workflows, read-only contents, timeout, immutable checkout, no persisted credentials |
| Main protection | PASS | Effective active ruleset, no bypass actors; current user cannot bypass |
| Legacy protection endpoint | PASS | Request returned 404: no legacy policy; effective active ruleset independently confirmed |
| Strict required CI | PASS | Three contexts bound to Actions app 15368; strict freshness enabled |
| Secret scanning / push protection | PASS | Repository API reports enabled; detection effectiveness not exhaustively tested |
| Dependency/security depth | PARTIAL | Actions updates and basic patterns exist; no comprehensive dependency/license or runtime security engine |
| Public content and history | PARTIAL | Pattern scan of all 25 initial reachable blobs found no credential/private-path markers; manual text/image review; not exhaustive detection or provenance certification |
| Project skills/agents/hooks/MCP | PASS | No repository implementations/configuration existed; none silently enabled |
| Host skills/agents/hooks/MCP | PARTIAL | Available catalog, host roles, tools and native MCP listing inventoried locally; not bundled or exhaustively exercised |
| Applicable instructions | PARTIAL | Complete discovered global instruction pages read, integrity pin checked; new public AGENTS/modules read; native session discovery overrides not independently attested |
| Runtime tests and benchmarks | NOT_RUN | No runtime exists; no ECC parity or superiority claim |

The legacy endpoint's absence is not a failed main protection check. Its request
was executed and returned 404. Enforcement mutation probes remain NOT_RUN.

## Defect found and corrected

The ruleset required `documentation / validate`, `repository-validation / validate`
and `security / validate`, but all existing check runs were named `validate`.
Observed on [the prior dependency PR commit](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/5bbede0d493779817532b4859a5f69af96b2b57e).
The three workflow jobs now have explicit display names matching the required
contexts. Their triggers, assertions, required rules and checkout revision are
preserved. No protection was weakened.

## GitHub qualification

Control [PR #2](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/2):
`qualification/stage-00-foundation` → `main`. No merge or auto-merge was invoked.
Branch creation, commits, push and PR creation succeeded through actual operations.
The branch began at an older known ancestor to test freshness without changing main.

| Probe | Head SHA | Observed result |
| --- | --- | --- |
| Initial negative documentation probe | `3e16d5a3966472023592b682f4e27ddc17b615bb` | Required names recognized; banner absence failed documentation; branch BEHIND |
| Freshness isolated with green CI | `e6172570e3ac912593e5b49b8666e743f7ce3ebf` | All three required checks SUCCESS; GitHub merge state BEHIND |
| Failing required CI isolated on current base | `971c2dfb9264eb41f2a9fad80e4a8c58e312c0b9` | Documentation FAILURE, other two SUCCESS; merge state BLOCKED |
| Restored foundation proposal | `bfd4b5fbb1d589702f41cb9d8c2d8c457fffff9d` | All three required checks SUCCESS; GitHub merge state CLEAN; auto-merge absent |

The base SHA in these observations was
`39d8ed98aa5ba677ffe45716cca0a6f82a93e32e`. The topic branch incorporated main
before the isolated failure probe. Banner restoration uses the original public
bytes, SHA-256 `681de2fbd8fc3abf49364c038e197fb99360ba2ba9f10b02a1ba7ce6c54b1b30`.

Freshness evidence: [documentation](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49043292812/job/150854547776),
[repository validation](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49043292838/job/150854547661),
[security](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49043292841/job/150854547494).
Failure-block evidence: [expected missing-banner failure](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49043484463/job/150855158696),
[repository validation success](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49043484451/job/150855158742),
[security success](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49043484569/job/150855159856).

Restored foundation evidence (all **PASS**, completed by 2026-12-13T00:12:13Z):
[documentation](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49044314660/job/150857872159),
[repository validation](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49044314666/job/150857872184),
[security](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49044314658/job/150857872217).
The reporting follow-up commit is also subject to all required checks; its exact
head SHA and check URLs are recorded in the PR verification section after push.

**PASS:** observed protected merge states, strict freshness and failing-check gate.
**NOT_RUN:** merge API rejection, direct-main push, deletion and force-push probes.
These were intentionally not attempted. The evidence is effective configuration,
actual CI and GitHub's read-only merge state, not a destructive enforcement test.
No merge attempt should be inferred from `mergeable: MERGEABLE`, which indicates
conflict-free merging rather than satisfaction of required policies.

## Deliverables and verification

- [AGENTS.md](../../AGENTS.md): public entry point and scoped instruction hierarchy.
- [Engineering standards](../development/standards.md),
  [workflow/user contribution guide](../development/workflow.md), and
  [evidence/continuity](../development/evidence-and-continuity.md).
- [Stages 01–06 plan](../planning/stages-01-06.md): complete feature-ledger method,
  five-way decisions, design gates and benchmark protocol requirements.
- Aligned README/ROADMAP, updated contribution/security guidance and CHANGELOG.
- `.gitignore` for local evidence, environment files and routine generated state.
- [Checkpoint](stage-00-checkpoint.md); PR and CI evidence above.

No new runtime dependencies, custom hooks, duplicate CI framework or core modules
were added. Existing CI assertions provide the foundation tests. Local exact
documentation/security payloads passed; 34 relative file links resolved; the
banner matched main byte-for-byte; the 27-file staged publication scan and 31
pre-commit historical blobs had no pattern findings. The post-commit scan at
`bfd4b5f` covered 44 reachable blobs with no findings. `git diff --cached --check`
passed. Evidence commands: extract and execute each existing workflow heredoc
without alteration, scan `git ls-files` and `git rev-list --objects --all`, and
resolve relative Markdown file targets. Local helpers/results are retained in
ignored `.local/stage-00/`; CI links provide public execution evidence.
Local YAML CI execution requires PyYAML, which is not installed; no
host package installation is performed. Remote CI uses its existing pinned
PyYAML dependency.

Independent review: **PASS** for the foundation proposal at `bfd4b5f` against the baseline.
A separate reviewer found no blocking correctness, privacy or CI defects, reran
the documentation/security payloads and 34 relative links, and independently
queried effective rules and the BLOCKED negative probe. One P3 status-label
ambiguity was corrected: the legacy protection audit request ran and returned 404.
The reviewer also executed the local command documented in the development guide.
See [the review record](stage-00-review.md) for scope and resolutions.
Final publication checks and the report-only closure review are recorded in
[PR #2](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/2), which carries
the exact final head/check evidence without a self-referential report commit SHA.

## Tools, limits and next decision

Tools: Git, authenticated GitHub CLI/API, Python, native host capability discovery
and a separate review agent. Host-specific skill inventory and instruction
sources are retained locally and excluded from public artifacts. Public project
operation does not depend on them.

Known limits: basic CI checks do not test runtime, comprehensive secret detection,
license compatibility or all host integrations. The inherited banner's original
provenance is not independently certified. GitHub requires zero approving human
reviews in the current ruleset; independent stage review is a project requirement,
not a server-enforced human approval. Private vulnerability reporting has not been
live-qualified. No native session-override attestation or performance benchmark
exists. These limits prevent broader claims, not the observed GitHub gate results.

Owner decision: review Stage 00 and PR #2 before any merge. No automatic transition
to Stage 01 is authorized. The next suggested scope after acceptance is the pinned,
comprehensive ECC audit defined in the plan.
