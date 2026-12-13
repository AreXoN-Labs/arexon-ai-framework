# Stage 04 — System Architecture Design

Historical pre-acceptance record. See [Stage 04 acceptance closure](stage-04-acceptance.md) for owner acceptance, exact unchanged PR #6 merge and post-merge CI; qualification remains PARTIAL. Stage 05 was subsequently authorized.

Overall status: **PARTIAL / PROPOSED**. Architecture is prepared for independent
review and owner acceptance. No production implementation, installable framework,
qualified adapter or benchmark result is claimed. Stage 05 has not started.
[Stage 03 acceptance closure](stage-03-acceptance.md) records unchanged accepted
head, normal merge, three post-merge CI successes and clean synchronized main.

## Proposed architecture and technologies

Nine logical components in one local trusted modular monolith, not nine services:

| Owner | Responsibility |
| --- | --- |
| C01 | Kernel, typed contracts and project identity |
| C02 | Policy, admission, rights and credential boundaries |
| C03 | Sources, Smart Reader, hierarchy, provenance and context |
| C04 | Package metadata, skill/agent selection and lifecycle plans |
| C05 | Task coordination and later bounded execution/workflows |
| C06 | Project state, artifact publication, memory and recovery |
| C07 | Evidence, verification, gates, telemetry and benchmarks |
| C08 | CLI, independently negotiated client/model/protocol adapters and future UI |
| C09 | Distribution, ownership-aware lifecycle and read-only diagnostics |

Propose **Python / CPython 3.14 family**, embedded project **SQLite**, strict
**JSON/JSONL** interchange and read-only human **TOML 1.0**. Runtime versions/builds,
SQLite options and artifact hashes are not yet selected/qualified. Go remains a
serious native-delivery alternative if Python packaging/resources fail. TypeScript
is optional future UI/client work; Rust is deferred until a measured bottleneck or
native security boundary justifies it. JavaScript and YAML were compared; neither
adds a mandatory initial runtime/configuration parser. No dependency was installed.

There are **22 conceptual ports and 18 proposed ADRs** with alternatives, evidence,
consequences, risks, limitations and reconsideration conditions. Stage 05 must still
specify normative schemas/CLI/errors/canonicalization/resource ceilings and precise
versions/fixtures after architecture acceptance. The [architecture guide](../architecture/system-design/README.md)
links every requested technical document and machine-readable register.

## Source and requirement reconciliation

Frozen accepted base: `d895ffa49f9241dfe69c4b35665703df87e4f204`.
All **179 public tracked input files** independently verified against Git blobs and
SHA-256. Full accepted catalogs, sources, reviews, rights and limits remain the
input chain, not only summaries. New official-document observations are separately
identified by version/section/date, never mixed into accepted ECC/client SHAs.

| Allocation scope | Accounted result |
| --- | ---: |
| Accepted catalog | 88 records: 87 target candidates + 1 justified branding exclusion |
| Unallocated candidates | 0 |
| Accepted prerequisite edges | 334, all retained separately from code imports |
| Innovation research views | 28, shared owners rather than one module each |
| Specialist package families | 21, on-demand only; content qualification retained |
| Potential compatibility cells | 69, native compatibility NOT_RUN |
| Owner architecture areas / numbered scope groups | 30 / 18 |
| Foundation / MVP contracts | 9 / 8, exact accepted criteria and topological order |
| Proposed acceptance plan | 88 behavior-specific criteria, runtime NOT_RUN |

Each target keeps its complete accepted-record identity, original decision/cohort/
permissions/criteria/statuses, accountable owner, interfaces, ADRs and future tests.
Architecture dispositions are separate from accepted eight-way research decisions.
Full ledger accounting does not prove complete ECC semantics/parity or rights.

## Efficiency, security, state and useful first delivery

Select small package/agent metadata before bodies, retain hierarchy and active
constraints, reuse only fresh scoped provenance, read incrementally and invalidate
affected sources/evidence after changes. Deterministic checks replace unnecessary
model work. ECO/BALANCED/QUALITY/DEEP AUDIT vary optional exploration/delegation,
never mandatory instructions, safety gates, tests or independent review. Usage
records distinguish native/estimated/unavailable, counter subsets, retries, children,
cache and framework overhead. No percentage saving or measured resource benefit.

Default-deny policy, authentication, authorization, component trust, OS confinement,
files/network/commands/secrets, extensions, publication and updates are separate
controls. Untrusted package/adapter code cannot import into core. Absent qualified
confinement blocks untrusted execution. A local completion gate or Codex file
handoff cannot control all actions of an external host. Eighteen explicit threat
scenarios identify cross-component controls and residual limits.

SQLite transactions and owned artifact publication use an explicit generation/
fence/reconciliation model; database commit does not include files/services.
Concurrent CLI launches, crashes, changed sources/config, missing artifacts and
unknown external acknowledgment require separate handling. Retention covers raw/
derived stores, journals, backups and exports; immutable identity is not permission
to retain secrets indefinitely or a guarantee of forensic deletion.

First useful slice: an offline source-grounded task/evidence pack for original
synthetic document/data/software fixtures, with prepared instruction context,
deterministic evidence checks and a distinct reviewer. The nine Foundation contracts
precede eight MVP contracts. Developer wheel/app-only install is a delivery enabler,
not full Alpha update/repair/installation parity; beginner bundled runtime and each
OS/native client require separate later admission and tests. No arbitrary execution,
model account, full skill library, scheduler/observer, GUI or server is in MVP.

## Verification, review and publication

- Architecture-data validator: PASS for exact frozen inputs, complete allocations,
  preserved criteria/statuses, port references, declared import DAG and delivery order.
- Original regression suite: **21 cases PASS** (1 positive / 20 negative mutations).
  [Results](../architecture/system-design/validation-results.json). These are research
  consistency tests, not production/runtime architecture tests.
- Independent complete-stage review: see [review record](../architecture/system-design/review.md)
  for exact artifact identity, findings, resolution and limits; pending review is not PASS.
- Final outgoing all-size content/history privacy/license scan and required exact-head
  GitHub CI are recorded in the PR verification snapshot after publication.
- Required contexts: documentation / validate; repository-validation / validate;
  security / validate. Foundation CI does not qualify native runtime or license chains.

## Open conditions and acceptance boundary

Exact runtime/build pins, beginner artifact trust/signatures, native path/storage/
isolation/client behavior, resource measurements, detailed schema/fixture contracts,
rights/notices/contribution/model/data/service chains and later release scope remain
unresolved or unexecuted. All accepted semantic sampling/closed-engine/ECC isolation/
SLSA/native-discovery limits remain unchanged. [Full limits](../architecture/system-design/known-limitations.md).
No competitor code/prompt/test or private source/configuration is published.

Tools/skills: Git/GitHub CLI/API, official web and OpenAI documentation, Python
stdlib source/register checks and separate AI review; efficient-execution,
research-first, GitHub CLI, OpenAI docs and code-review procedures. No global or
private installation/configuration, hooks or observers were changed.

Branch: `design/stage-04-system-architecture`. The enclosing commit and PR's external
final-head snapshot supply actual local/remote SHA and CI URLs; this report cannot
contain its own commit hash. Keep the Stage 04 PR unmerged for owner acceptance.
**Stop before Stage 05 and all production implementation.**
[Checkpoint](stage-04-checkpoint.md).
