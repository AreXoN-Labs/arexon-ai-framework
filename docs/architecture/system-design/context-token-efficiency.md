# Context and token efficiency architecture

Status: **PROPOSED / PARTIAL; savings and runtime measurements NOT_RUN**. C03 plans
context, C04 selects bundles, C05 bounds work and C07 accounts for actual usage.
Efficiency reduces optional work and repeated acquisition without weakening mandatory
instructions, security, acceptance tests or independent review (ADRs 007/008/014).

## Selection, incremental work and freshness

Discover package/agent metadata first and load only task-relevant approved bodies.
Role count is not a reason to spawn agents. Shared manifests and exact-content
identities expose duplicate instruction bodies while retaining their scope, origin
and precedence; equal bytes under different host scopes are not silently erased.
Semantic conflicts need explicit resolution/provenance, not lossy hash deduplication.
Cache keys include project, source version, policy/config/bundle/client identity,
transform/version and permission scope. Before reuse, validate current source identity
and access. A cache hit never re-grants permission or proves native model retention.

Use changed-file/source/record analysis and dependency lineage to reacquire affected
material, while keeping valid unaffected observations. Filesystem watchers may be
optional invalidation hints only, never sole proof of freshness. Recheck identity
at the gate/use boundary; misses and unknown observations remain explicit. Resume
from verified task/checkpoint state without rerunning completed compatible work;
unknown effects need reconciliation, not automatic retries. Metadata, parsing,
hashing, schema checks, counters and simple assertions use deterministic code, not
an extra model call. Semantic judgment still needs suitable independent checks.

## Smart Reader

1. Resolve applicable sources through a pinned client discovery/authority descriptor.
   Distinguish host/system/owner/project/package/retrieved roles without inventing
   a universal native hierarchy. Unknown CLI/profile/managed overrides prevent a
   complete effective-source claim. Configuration inspection alone is insufficient.
2. Snapshot exact granted bytes with repository/revision/path/blob/digest/encoding
   and precise source locators. A path or branch name alone is not immutable identity.
3. Create an ordered page plan with original text boundaries, page IDs and coverage.
   Separate required instruction pages from selectively read ordinary documents;
   excerpts cannot be labeled full acquisition.
4. Emit bounded pages and obtain observable sink/client receipts where available.
   Reject missing, truncated, duplicated-out-of-order or changed pages. Hashes prove
   integrity only, not delivery. A stdout write proves emission to that sink, not
   that a remote model received/read the same bytes.
5. Track independent axes: source integrity, emission, client delivery completeness,
   active-constraint/context coverage and observed application on task fixtures.
   Past complete delivery is historical evidence, not proof every rule remains in
   the current context after compaction. There is no guarantee of semantic
   understanding or universal instruction compliance.
6. On drift/context switch/compaction, invalidate affected active-coverage and gate
   evidence, retain historical observations and reacquire required material. Native
   client gaps remain PARTIAL/BLOCKED rather than synthetic proof of delivery.

Documents and tool outputs stay untrusted content. Their instruction-like text
cannot redefine hierarchy, grant access, load a package or request an external action.
Conflicts and unresolved scope are first-class outputs. The reader does not bypass
host limits by silently dropping rules. If required material/active constraints
cannot fit safely, split the task with explicit scope, checkpoint or return BLOCKED.

## Execution profiles

| Profile | Optional work policy | Mandatory invariants |
| --- | --- | --- |
| ECO | Minimal justified bundle shortlist; deterministic checks first; no optional agent delegation or speculative retrieval | Full applicable instruction acquisition, permission/security gates, required tests/review unchanged |
| BALANCED | Targeted retrieval and reuse of fresh evidence; optional extra work only with task value and a declared budget | Same mandatory gates; no silent paid/provider fallback |
| QUALITY | Broader cross-checks and independently scoped optional reviewers where evidence warrants | Same mandatory gates and exact source/review scope |
| DEEP AUDIT | Full declared audit universe and contradiction/negative-case analysis; bounded queue, not blanket fan-out | Complete required scope or honest PARTIAL/BLOCKED; no fabricated completeness |

Profiles are task plans, not changes to host model/reasoning/permissions. No fixed
percentage savings, universal context window or measured cost is assigned. Optional
concurrency defaults to one; higher bounded concurrency requires capacity evidence
and a task-specific grant. A required independent review still runs in ECO; its
budget is reserved before optional exploration. User-specified requirements outrank
profile shortcuts. Exhaustion leaves a resumable partial result instead of lowering
the acceptance bar. Learned/lossy compression remains research/off by default.

## Usage accounting and admission

Record input/output/cache/reasoning counters only with explicit provider/client
semantics and provenance. Cache/reasoning may be subsets of other counters; do not
sum subsets twice. Store raw observations plus aggregation kind (delta/cumulative),
attempt/session/child IDs, reset markers and mapping version. Missing counters are
UNAVAILABLE; heuristic bytes/token estimates are ESTIMATE; available native counters
are NATIVE_OBSERVATION, not automatically billing truth. Detect duplicate/out-of-order
usage events and reconcile retries, failed requests, child agents and framework
content overhead. An opaque host can leave additional overhead unknown.

Reserve request/context/spend capacity before optional work and reconcile observed
usage afterward. Unknown price or usage cannot be zero or an enforceable monetary
cap; block a promised hard spend bound unless a qualified external control provides
it. Pricing needs currency, date/version, provider/cache/tool rates; estimates and
billing reconciliation remain separate. Future benchmarks measure correctness,
required-instruction preservation and quality alongside all-attempt cost/time,
not only a shorter prompt. No savings claim is made by this design.
