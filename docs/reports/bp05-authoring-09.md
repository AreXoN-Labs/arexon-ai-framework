# BP05 authoring09 — agent need and decision reuse

**PARTIAL. Code/tests PASS; full owner selection acceptance FAIL.** The new cohort
reaches95% exact stages and100% required-skill recall, but omits one required
agent/instruction body. No native, installed-client or platform qualification.

## Working changes

- [SelectionSession](../../src/arexon/cli/semantic.py) adds an opt-in NEED_BASED
  profile. Optional candidates require stage evidence, matching specialty, expected
  output and contribution beyond selected skills; explicit OMIT is supported.
  LOW/UNRESOLVED blocks preparation. Host-required actors survive; all raw proposed
  actor Skill dependencies survive withholding. Additive revisions cannot withdraw
  a USE actor. No actor is launched and model assertions are not semantic proof.
- [DecisionCache](../../src/arexon/cli/decisions.py) stores bounded owned first-round
  decisions, scoped to task/stages/catalog/source digests/policy/model-context epoch
  and implementation. Hits cross validation again; corruption rejects/evicts.
  Changed scope/metadata/implementation misses. It is separate from delivery cache.
- INDEX discovery explicitly marks shortened160-character descriptions; bounded
  snapshot-bound full-detail lookup is available. The cohort used FULL83descriptions;
  INDEX quality/performance is NOT_RUN. The tiny synthetic demo's INDEX1690B exceeds
  FULL1549B; no universal index saving is claimed.
- [Acceptance helper](../../src/arexon/performance/acceptance.py) and
  [process tool](../../tools/check_selection_acceptance.py) prevent95% stage tolerance
  from hiding missing required Skill/Agent/Source groups. Actual count reports for
  AI/HYBRID exit1 with full diagnostics. Synthetic valid/invalid reports verify
  exits0/1/2. PASS is counts-only, not measurement authenticity or native acceptance.

See the [source guide](../development/bp05-hybrid-selection.md) and explicitly
**synthetic** [two-cache demo](../../examples/bp05_agent_selection.py). The demo does
not substitute for the actual host-model choices below.

## Original four failures

The prior two documentation-agent extras overextended project-documentation duties
into skill editing/stocktake. The explorer extra confused assigning investigations
with performing exploration; its unallowed body also invalidated the second stage
through the unchanged request-union guard. Three extra actors/bodies caused four
failed stages:11,337original body bytes/12,820frame bytes, without missing skills.

All original choices/results remain retained. Current LEGACY replay matches all36
old selected-ID sets, metadata hashes and quality results:36/40exact unchanged.
Separate **known-feedback regression**, using the owner's accepted error analysis
and actual current model OMIT/USE decisions, reaches4/4previously failed stages with
all original Skill choices preserved. This is not unseen evidence.

The legacy orchestration stopped once on a phase-label lookup before preparing the
third known case. The first38outputs were recovered from saved receipts/typed
metadata/observations without rerunning; only the unprepared third case ran once
following transport correction. Its earlier in-memory current-frame-hash arrays
were not retained, so this is not full newly retained legacy frame qualification.
One14,625B prior hybrid source was reconstructed and verified against its exact08
SHA for rollback/comparison; no repository/runtime copy was made.

## New independent selection benchmark

Independent36tasks/40stages/9families, gold source-fit/novelty reviewed before any
outcome. Four source files, unchanged18rule files, truth, method, catalog and request
were frozen before task reveal. The existing current-session model read all36tasks
and83complete descriptions and made one immutable choice set. No simulated model,
heuristic generator, gold copying or post-outcome selector/choice repair was used.
Both AI_HOST and HYBRID honor the same USE/OMIT decisions. Broad earlier session
knowledge is disclosed; this is cooperative host selection, not isolated inference
or authenticated installed-model integration.

| New cohort | Rules | AI host | Hybrid |
| --- | ---: | ---: | ---: |
| Complete first preparations | 34/36 | 36/36 | 36/36 |
| Exact stages | 8/40 (20%) | 38/40 (95%) | 38/40 (95%) |
| Required Skill groups matched | 26/50 | 50/50 | 50/50 |
| Required Agent groups matched | 6/7 | 6/7 | 6/7 |
| Required Source groups matched | 69/97 | 96/97 | 96/97 |
| False Agent selections | 25 | 0 | 0 |
| Owner acceptance | FAIL | FAIL | FAIL |

AI/HYBRID Skill precision98.18%, recall100%, mixed F199.08%; Agent precision100%,
recall85.71%, mixed F192.31%; Source precision99.05%, recall98.97%, mixed F199.01%.
Mixed F1 combines allowed-ID precision with canonical required-group recall; strict
scores and counts are retained in [JSON](bp05-authoring-09.json). All55explicit Skill
occurrences remain55resolved; no closure additions on this already closed cohort.
The cohort therefore shows no hybrid semantic advantage over these same AI choices.

| Comparison | Prior08 cohort | New09 cohort |
| --- | ---: | ---: |
| Exact stages | 36/40 (90%) | 38/40 (95%) |
| Required Skill recall | 100% | 100% |
| Agent precision / recall | 89.29% / 100% | 100% / 85.71% |
| Extra Agent occurrences | 3 | 0 |
| Missing required Source groups | 0 | 1 |

These are different cohorts, not a paired causal improvement estimate. The new
model considered14actor candidates, used10and withheld4. Suppression improved
precision but must not be accepted at the expense of required role instructions.

Two retained failures: h09-022 adds article-writing to an SDK reference task
(2,926body/3,407frame bytes); h09-032 withholds the required code-reviewer role/body
while organizing review gates. The latter confuses selecting required role guidance
with engaging an actor. A later solution must preserve such guidance without
unnecessary execution; neither known answer is patched into the selector.

**Acceptance correction:** the frozen private aggregate's PASS covered only
host-mandatory instructions and selected closure, not every semantic required body.
It was under-scoped relative to the owner's existing requirement. Original protocol,
raw evidence and scores are unchanged. A separate owner overlay and the new
acceptance-only process gate correctly report FAIL for the missing Agent/Source.
This post-measurement gate repair does not rerun or alter selection.

## Cost and cache

| Source measurement, median | Full reference | AI host | Hybrid |
| --- | ---: | ---: | ---: |
| Canonical packet bytes | 1,167,673 | 60,990 | 60,990 |
| Preparation only, ms | 418.120 | 182.864 | 183.707 |
| Cold boundary + preparation, ms | 419.340 | 271.395 | 269.928 |
| Python traced peak bytes | 4,839,416 | 4,526,289 | 4,526,460 |
| Primed delivery preparation, ms | NOT_RUN | 45.282 | 44.016 |

Packet reduction94.7768% is diagnostic, includes the failed cases and missing body,
and cannot qualify reduction **without completeness loss**. Body median20,480B.
Rules comparable-only92.8033% over34/36pairs is whole-cohort UNQUALIFIED.
Python traced allocations exclude the existing corpus and are not RSS/native heap.
Cache incremental traced peaks are about2.237MB, excluding the existing prime.

The historical266.801s and current155.126s intervals each measure complete host
read/reason/tool/serialization workflows for different36-task batches, not pure
inference, per-case latency or a causal speedup. Current request77,890B already
includes catalog58,058B; proposal18,854B. Request+proposal+one logical delivery per
case is a2,420,697B artifact proxy, not total provider traffic or token usage.
Provider model ID, inference/billable call count, input/output/cache tokens and
money remain UNAVAILABLE. Framework provider API requests:0; existing-host inference
is not claimed free.

Delivery-cache plan/ID/quality/byte equality36/36and decision-reuse equality36/36
PASS per model arm. Each per-case decision cache has one entry/default capacity32;
three untraced plus one allocation sample yield144HIT per arm, no MISS/eviction
because deliberately primed. Invalidation/tamper cases are separately unit-tested.
Decision reuse still validates a fresh session and prepares a cold delivery: hybrid
prepare183.048ms, plus setup/revalidation, with separate89.878ms initial prime.
It is not a cheap44ms delivery-cache hit or complete cold end-to-end/provider time.
No additional model decision was made for these cache trials. No statistically
qualified no-regression claim follows from different cohorts/host conditions.

## Tests, independent review and next use

168source methods PASS normal3.226s and optimized3.239s on the retained interpreter,
including real child-process exit checks. Independent12agent/cache methods PASS
normal/optimized; independent6acceptance methods PASS normal0.339s/optimized0.338s,
with direct optimizedCLI0/1/2checks. Source review found no remaining actionable bug
in that scope. Model need assertions remain fallible.

Independent pre-outcome gold/method review and offline evidence reconciliation PASS:
284complete outputs,1,002original frame hashes,52,142typed references and886manifest
pins. Both failures and ownerFAIL confirmed without model/candidate reruns. This is
AI review and finite oracle evidence, not human GitHub approval or generalized quality.

The [actual-client comparison](../development/client-comparison.md) and pinned
[27-trial plan](../../examples/client-comparison/plan.json) cover three original MIT
tasks, identical conditions, pristine resets, balanced order, real token receipts
and separate blind executable/manual acceptance. An independently authored private
harness is frozen; its initial incomplete fixture gives expected CSV/retry failures
and flag-behavior PASS. **Actual Codex / ECC / AreXoN trials: NOT_RUN.** Native
isolation/effective configuration/telemetry admission are still prerequisites.

Next functional issue: distinguish required reviewer-role guidance from actor
execution, preserve it under uncertainty, and reduce nonessential writing guidance.
The present new-cohort failures remain immutable regression evidence; a future
qualification must use another independently sealed cohort, not replay them as new.

## Original capability accounting and boundaries

Only UCF001/012/052/082/083 scope/evidence updated. All87IDs, original phases/statuses,
platform/ECC axes and acceptance locators preserved; no IMPLEMENTED/VERIFIED promotion.
All6original integrated BP05criteria remain PARTIAL,0/6fullPASS. No inferred code
completion percentage. All11foundation limitations and C09 allowlist unchanged;
Seatbelt and FS-P03-B separately BLOCKED with no retry. Reference runtime/source/
manifest/wheel/bootstrap/state preserved. No new dependency, runtime rebuild, global
configuration change, publication, PR11 merge or BP06.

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

Exact measured-source/acceptance-only hashes, metric/raw/capture/derivation pins and
all counts are in JSON. Raw/gold/original licensed corpus remain local ignored
KEEP evidence; public numeric summaries alone are not a self-contained reproduction
fixture. Native FILE/SQLite/installed CLI/client delivery/application, hostedCI and
YAML validation are NOT_RUN here. Source integrity does not attest native effective
instruction-discovery configuration. No actual token-saving or native Codex/ECC
superiority is established.

Storage observation: before 61440000000B free, after 59801600000B. Own private evidence measured 15753206logical bytes/491files, all KEEP with golden/rollback/uncommitted holds. Hostwide free-space delta is not attributed to this task; APFS exclusive allocation is unknown. CRITICAL/unverified hardware blocks large-write admission; only small source/evidence work was performed. No cleanup or full copies.

Final bounded20-file public review PASS (reviewed fingerprint `6717358794d13b803007d2d89335f81dcb7ee7e326d868bb6ccdc2f32298196d`, SHA map receipt `f28ce3`). The subsequent report-only additions are frozen full-reference numbers and review/check receipts; final hashes are in an external manifest, avoiding self-referential report hashes. Documentation/security embedded payloads, register validation, relative-file links, limited privacy patterns and diff whitespace checks PASS. YAML/hosted/native checks remain NOT_RUN as scoped above.
