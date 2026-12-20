# BP05 authoring10 — scoped skills and required role guidance

Status: **PARTIAL**. Source implementation/tests pass. The new sealed selection
benchmark retains every required Skill, Agent and Source group, but its frozen
exact-stage gate **FAILS at 37/40 (92.5% < 95%)**. Actual downstream Codex/ECC/AreXoN
comparison remains BLOCKED, all 27 trials NOT_RUN. Product value over those clients
and real token savings have not been established.

## Implemented and tested

The opt-in `SCOPE_BASED` profile extends the existing host-proposal protocol;
LEGACY and NEED_BASED remain comparison paths. Generic Skill assessments separate
USE/OMIT/UNRESOLVED. Host-mandatory roots and declared transitive dependencies
override optional omissions; low confidence/unresolved requirements stop preparation.
Required role guidance now retains role metadata and instruction bodies independently
from an engagement decision. An empty role-source binding fails INCOMPLETE.
No role label launches an agent or admits access. Additive refinement cannot remove
required guidance. Selector/code/context identity changes invalidate cached choices;
hits are revalidated in a fresh session before existing page/body checks.

These are structural controls, not proof that a model has recognized every semantic
requirement. Integrity, complete preparation, permissions, delivery and confirmed
use remain separate. See [the protocol guide](../development/bp05-hybrid-selection.md).
No case IDs, Skill names or benchmark answer tables were added to product code.

180 source methods PASS normal 3.960s and optimized 4.083s on the retained interpreter.
The 12 new methods cover distinct nonmandatory role-body bytes, empty bindings,
Skill/actor dependency overrides, uncertainty, revisions and cache identity.
Independent review ran 12 normal/optimized methods (0.537/0.505s) plus targeted
closure/binding probes; no remaining actionable source defect in that scope.
No new dependency, runtime rebuild or native integration test was introduced.

## New independent selection benchmark

Separately, the **known09 feedback regression** now completes 36/36 tasks and 40/40 exact
stages against unchanged gold09, compared with 38/40 previously. All 55 original raw Skill
candidates and 14 raw actor candidates remain; ROOT explicitly omits the writing Skill
and requires reviewer-role guidance while its engagement stays OMIT. Required groups
are 50/50 Skills, 7/7 Agents, 97/97 Sources; zero outside-allowed selections. This verifies
the two known corrections through the generic protocol. It uses disclosed feedback,
not unseen qualification, new inference or a measured speedup. Original09 results,
choices and evidence remain immutable. The new benchmark below is independent.

36 new tasks / 40 stages, four tasks per nine task families, use the retained licensed
ECC/Superpowers corpus: 66 Skills, 17 Agents. Two provenance-unresolved bodies remain
excluded. Independent gold/method review and source/truth/method freezes precede
ROOT's actual cooperative model choices. ROOT read complete task texts and original
catalog descriptions without gold; all arms and end-pin checks closed before
outcomes were disclosed. No source, choices, gold or scoring repairs followed.
Prior conversation/evaluator knowledge and cooperative shared-filesystem blinding
are disclosed; this is not isolated provider-authenticated inference.

| Variant | Exact stages | Skill P / R / mixed F1 | Agent P / R / mixed F1 | Source P / R / mixed F1 |
| --- | ---: | ---: | ---: | ---: |
| Rules | 9/40 | 42.42 /44.68 /43.52% | 49.02 /83.33 /61.73% | 59.24 /70.97 /64.57% |
| AI host | 37/40 | 89.66 /100 /94.55% | 100 /100 /100% | 94.34 /100 /97.09% |
| Hybrid | 37/40 | 89.66 /100 /94.55% | 100 /100 /100% | 94.34 /100 /97.09% |

P counts selected IDs inside the frozen allowed set; R counts matched required
groups. “Mixed F1” is their harmonic mean, not conventional single-population F1.
JSON also retains strict-group precision/F1. Required groups: 47/47 Skills, 6/6 Agents,
93/93 Sources for both model paths; no omissions. All 36 first preparations complete;
host-mandatory instructions and selected declared closure retained 36/36. Both cache
paths preserve all 36 plans/quality/packet bytes per model arm. AI and hybrid share one
immutable choice set; hybrid adds 0 Skills here. This does not prove a semantic
improvement over raw AI on this already closed cohort.

60 raw Skill candidates have 58 USE / 2 OMIT; both omissions take effect. Eight required
role-guidance bodies remain, including three engagement-OMIT roles. Five roles are
engagement candidates; **no agent was executed**. Decision reuse has 144 hits per
model arm across 36 independently primed one-entry caches, not a population hit rate.
Invalidation/tamper cases are separately unit-tested.

The frozen oracle reports six outside-allowed Skill occurrences and their six
instruction bodies across three stages:

- h10-024/phase-1: systematic-debugging, its verification dependency, living-docs-governance.
- h10-035/phase-1: systematic-debugging and its verification dependency.
- h10-035/phase-2: verification-before-completion.

Independent review finds a real interpretation limit: the original debugging
description says to use it for any bug/unexpected behavior, and task035 diagnoses a
dimension mismatch. Living-docs describes documentation/code drift, explicitly
present in task024. No preregistered universal “primary facet only” exclusion was
found; other tasks allow procedural support. These are **outside frozen allowed
sets**, not proven objectively unnecessary guidance. Scores/denominators/FAIL remain
unchanged. A future benchmark needs consistent pre-outcome optional-guidance
adjudication; this set cannot be relabeled PASS after seeing outcomes.

Independent offline reconciliation checks 288 complete observations, 944 original page
frame hashes, 52,774 typed references and 878 manifest pins. Evidence integrity PASS
does not override the failed quality gate or qualify actual task execution.

## Costs and performance boundaries

| Source preparation | Median prepare | Median packet | Python traced peak |
| --- | ---: | ---: | ---: |
| Full eligible reference | 455.058ms | 1,167,673B | 4,839,556B |
| Rules fresh | 215.374ms | 78,519.5B | 4,069,917.5B |
| AI host fresh | 171.502ms | 56,862.5B | 4,527,055B |
| Hybrid fresh | 179.020ms | 56,862.5B | 4,527,322B |
| Hybrid delivery-cache hit | 43.296ms | 56,862.5B | 2,237,641B incremental |

Hybrid cold boundary+prepare median 266.118 ms; setup and model workflow are separate
from prepare. Cached preparation excludes its separately traced 855.942 ms prime;
tracing adds overhead. Python allocation excludes pre-existing corpus, native heap
and RSS. Full reference is one task-invariant preparation with three trials:
metadata 293,102 B + page frames 874,571 B; original bodies 808,149 B.
The 95.1303% median packet reduction includes all comparable pairs, even incorrect
stages. It is a byte diagnostic, not token savings or complete quality qualification.

Actual model read/reason/capture workflow: **175.272s for the whole cohort**, including
tool/serialization overhead, not pure inference or per-task latency. Complete
decision request 78,999 B includes the 58,058 B catalog; proposal 72,728 B. The larger
scope/evidence proposal is retained as measured overhead. Logical delivery total
2,237,140 B + request + proposal = 2,388,867 B artifact proxy, excluding unavailable
provider/tool overhead and without charging shared AI/hybrid input twice.
Provider-resolved model/reasoning, inference/billable call count, input/output/cache
tokens and monetary cost are **UNAVAILABLE**, not zero. Framework provider API
requests: 0. No free-inference, token-saving or total-cost superiority claim follows.

A separate preregistered **NEED_BASED compatibility performance screen** runs the
same 36 known09 tasks/immutable original choices against old09 and new10 code. All 36 pairs
have identical selected sets, client metadata, plans and original frame hashes;
no failed/drifting pairs are excluded. Three untraced cold trials alternate AB/BA;
both arms intentionally reproduce original09 selection, including its recorded
quality failures. This is separate from the corrected known-feedback run.
Allocation is measured separately. Median paired AFTER/BEFORE latency ratio 1.009107
(+0.91%; case-bootstrap 95% interval 0.999090–1.018047); traced peak ratio 1.000320
(+0.032%; interval 1.000197–1.000383). Ten thousand case-pair resamples use seed 1009.
Both fit the preregistered exploratory 10% engineering margin. This is a bounded
compatibility observation, not an owner-approved SLA, universal no-regression,
statistical equivalence or a cost qualification of the different SCOPE workload.
Absolute cold median-of-case-medians: 291.243 ms old, 295.945 ms new; these are distinct
from the median paired ratio. No actual provider/end-user latency is measured.

## Actual 27-trial admission

Read-only review confirms the retained reference wheel has 31 entries and lacks
`arexon/cli/workflow.py`, `semantic.py`, `decisions.py` and
`arexon/performance/acceptance.py`. Its SHA-256 is
`4ca94f9b4b2b636ddb22c7e5fa1476ed32e27b31272e2ff9daa1774287e0b531`.
This is retained-artifact evidence, not a full installed-state qualification.

The closed Seatbelt block has no new admitted resolution. Effective A/B/C arm
separation, actual active ECC integration, identical resolved model/reasoning and
initial conditions are unattested. C additionally needs a reviewed BP05 shipping/
native-client route. No admitted raw turn/thread provider-usage channel is available
here; tool output token budgets are not input/output/cache usage. Any future C total
must include catalog, AI selection/refinement, preparation and child usage without
double counting cached subsets or cumulative snapshots. FS-P03-B remains a separate
block, not an assumed universal cause.

Therefore all 27 actual trials are NOT_RUN; quality, actual tokens, total wall time,
errors, corrections and context preparation cost are UNAVAILABLE. No simulated
substitution or native retry occurred. See [the unchanged trial protocol and current
admission prerequisites](../development/client-comparison.md) and
[the plan](../../examples/client-comparison/plan.json).

## Accounting and remaining scope

Only UCF001/012/052/082/083 scope/evidence updated; all 87 original capability IDs,
phases, statuses, acceptance locators, platform and ECC axes preserved. Six original
integrated BP05 criteria remain PARTIAL, 0/6 full PASS. All 11 foundation limitations and
C09 shipping allowlist remain unchanged. Reference runtime/source/build manifest/
wheel/bootstrap/state are preserved. Seatbelt and FS-P03-B remain BLOCKED with no
retry. No new dependency, system/Homebrew change, publication, PR11 merge or BP06.

Exact source, freeze, raw and review pins are in [JSON](bp05-authoring-10.json).
Licensed raw corpus/gold/receipts remain ignored local KEEP evidence; the public
summary is not a self-contained reproduction dataset. Native FILE/SQLite/installed
CLI/client, hosted CI and YAML validation remain NOT_RUN here. Source integrity
does not attest native effective instruction discovery.

| Phase | Total | NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | PARTIAL | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 73 (83.91%) | 8 (9.20%) | 0 (0.00%) | 0 (0.00%) | 6 (6.90%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 3 (33.33%) | 0 (0.00%) | 0 (0.00%) | 6 (66.67%) | 0 (0.00%) |
| MVP | 8 | 5 (62.50%) | 3 (37.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 30 (93.75%) | 2 (6.25%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

Storage: both before and after free-space observations were 60,211,200,000 B; own private inventory 16,568,977 logical bytes / 490 files, all KEEP with golden/rollback/uncommitted holds. Inventory excludes its own and subsequent final receipts. Hostwide free-space delta is not attributed to this task; APFS exclusive allocation is unknown. Existing CRITICAL/unverified hardware admission remains; only small source/evidence work, no cleanup, global ledger writes or full copies.

Final independent offline evidence review PASS in its bounded scope: paired 72 outputs / 224 original frames / 13,066 typed references; known-feedback 36 outputs / 112 frames / 6,533 references. Ratios, seeded intervals, unchanged choices/pins and 40/40 known stages reconciled without preparation/model reruns. This is AI review, not human GitHub approval. Initial 13-file source/public draft review PASS; final report/source revision receipts are retained externally to avoid self-referential hashes. Documentation/security embedded payloads, exact register/delta validation, relative-file links, limited privacy patterns and diff whitespace checks PASS. YAML/hosted/native checks remain NOT_RUN as scoped above.
