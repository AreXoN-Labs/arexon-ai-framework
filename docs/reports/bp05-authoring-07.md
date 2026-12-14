# BP05 authoring07 — context-selection implementation and independent evaluation

**Package PARTIAL. Source implementation/tests PASS; unseen selection-quality targets FAIL; performance gate HOLD.** No full BP05/native/platform/distribution qualification, token-saving or superiority claim. No source or gold changes followed the fresh reveal.

## Implemented behavior

- Clause-local positive purposes and domains preserve multiple intents and caller stages. Specific frameworks remain distinct; ambiguous language-only clauses inherit a unique declared stack or receive bounded expansion and `REVIEW_REQUIRED`.
- Explicit required skill/agent/Source IDs precede optional budgets; selected roots retain complete transitive prerequisites and original instruction bodies. Unknown, disabled, cyclic or missing required inputs reject rather than disappear.
- Profile2.1 indexes inert original descriptions and declared primary agent purposes. Bounded coverage favors the requested specialist. This is host-curated advisory metadata, without model/tool/permission activation.
- Confidence is uncalibrated. Near-candidate expansion and unresolved-facet traces expose uncertainty; finite English rules do not guarantee semantic completeness.
- Cache identity includes actual called selector code and policy. Current getters reject a changed selector; retained immutable previews remain historical. Source/input/profile changes invalidate reuse. Client projection omits unrelated catalog bindings while retaining original full-input hashes, typed references and complete selected instructions.
- Quality measurement canonicalizes required alternative clauses and uses bounded one-to-one matching. Allowed-ID precision, required-group recall and their mixed harmonic F1 are separate from strict required-only diagnostics. Unallowed actual task-union Sources invalidate every stage of that request.

[Code](../../src/arexon/workflows/matching.py), [intent rules](../../src/arexon/workflows/intents.py), [regression tests](../../tests/test_bp05_selection_intents.py), [MVP guide](../development/bp05-mvp.md).

## All seven original errors

| Known stage | Cause category and specific defect | Correction |
| --- | --- | --- |
| audit02.s1 | Classification/semantics/priority: incidental “evidence” loaded research guidance | Positive requested purpose; no weak optional padding |
| data02.s1 | Metadata/semantics/classification: schema/contract matched migration vocabulary | Separate data-contract and migration purposes/domain scope |
| docs02.s1 | Classification/priority: documentation history became Git work | Require positive Git action; preserve documentation purpose |
| project-management02.s1 | Metadata/semantics/priority: item/plan matched text extraction | Distinguish triage from parsing; uncertain fallback exposed |
| multi01.s4 | Classification/priority: project guidance inserted into docs stage | Per-clause/stage purposes; separate stage mistakes from task-union bodies |
| multi02.s1 | Metadata/semantics/priority: general product ideas displaced concrete engineering plan | Planning obligation distinct from requirements/ideation |
| multi02.s2 | Multiple-intent priority/dependency activation: dominant FastAPI score suppressed pytest root and its TDD child | Independent implementation/testing coverage before optional budget; full closure |

Totals: six wrong skill decisions, three omitted required skills, three omitted instruction Sources and five excess task-union Source loads. The wrong project-flow skill in multi01.s4 introduced no extra task-union Source because an earlier stage already legitimately used it. No independent selected-root graph/transport defect explained these seven errors. Exact aliases and accounting: [error ledger](bp05-authoring-07-errors.json).

## Known regression versus independent evaluation

Original18-task/24-stage gold is unchanged. Historical authoring06 reported17/24 with its weaker oracle; applying the same preregistered task-union Source guard gives **15/24 before →24/24 final**. Required skills/Sources omitted3/3→0/0; wrong skill decisions6→0; excess Sources5→0. This is an author-visible regression set, not generalization evidence.

First independent36-task/44-stage trial remains immutable FAIL:6/44→8/44 exact; missing required skill groups12→14. Only its aggregate feedback reached the implementer before a generic metadata/agent-coverage improvement. That first cohort was not reused as a fresh trial.

A different independent agent then authored **36 new tasks,40 stages, four tasks per each of nine families**. Another reviewer checked public-source semantics and novelty before outcomes. Gold, protocol and source were frozen before execution. The implementer saw neither task text nor expected answers before final code freeze. Both serial baseline/current runs completed before reveal; there was no answer-driven implementation change or repeated trial. All planned cases remain in quality denominators.

| Fresh selective metric | Original baseline | Final selector |
| --- | ---: | ---: |
| Skills precision | 45.16% | 54.93% |
| Skills recall | 85.11% | 74.47% |
| Skills mixed F1 | 59.01% | 63.22% |
| Skills missing required groups | 7 | 12 |
| Agents precision | 39.39% | 50.98% |
| Agents recall | 68.75% | 62.50% |
| Agents mixed F1 | 50.09% | 56.16% |
| Agents missing required groups | 5 | 6 |
| Instruction Sources precision | 52.84% | 64.81% |
| Instruction Sources recall | 87.38% | 82.52% |
| Instruction Sources mixed F1 | 65.85% | 72.61% |
| Instruction Sources missing required groups | 13 | 18 |
| Exact whole stages | 3/40 (7.50%) | 16/40 (40.00%) |

Precision counts selected IDs allowed by gold; recall counts satisfied canonical required groups under one-to-one matching. The mixed F1 combines those two populations and is not a conventional single confusion-matrix F1. Strict group-only scores/counts, full-loading and cached scores are in [machine-readable results](bp05-authoring-07.json). Cache preserves the same selection mistakes. Full loading retains all required groups but0/40 exact stages due to irrelevant guidance.

| Fresh family | Baseline exact | Final exact |
| --- | ---: | ---: |
| architecture | 0/4 | 1/4 |
| code-audit | 1/4 | 2/4 |
| data-analysis | 0/4 | 2/4 |
| debugging | 0/4 | 1/4 |
| documentation | 1/4 | 2/4 |
| multi-stage | 0/8 | 0/8 |
| programming | 0/4 | 4/4 |
| project-management | 1/4 | 2/4 |
| testing | 0/4 | 2/4 |

## Target gates

| Required target | Final fresh result | Status |
| --- | --- | --- |
| 100% mandatory instructions/dependencies | Declared boundary + actual selected dependency/body closure36/36;18 semantic required Source groups omitted | Structural PASS only; semantic completeness FAIL |
| At least95% exact stages | 16/40=40%; needs at least38/40 | FAIL |
| No omitted required skills | 12 of47 required groups omitted | FAIL |
| At least90% median context reduction | 93.5893%, all36/36 comparable current pairs | PASS for bytes only; selections still incorrect |
| No significant preparation regression | Known18 selective median+11.24%, cached+7.40%; fresh median+3.22% across35/36 completed cohorts | HOLD; no equivalence or significance established |
| Correct cache | Current36/36 same plan/quality; selector/source/input invalidation tests PASS | PASS in supplied-source scope |

Declared mandatory retention does not prove that omitted roots were recognized. Completeness takes precedence; byte reduction cannot override failed quality gates. The baseline has one rejected request, so its whole-cohort context and cache-completeness goals remain UNQUALIFIED rather than silently dropping the failed pair.

## Size, time and memory

All figures below are the fresh cohort. Context is canonical client metadata plus every canonical page frame, not only instruction bodies. Timing is median across per-case medians of three untraced warm-process trials, with all metadata continuation pages inside the clock and setup/oracles outside. Full loading is timed once because the full packet is identical across cases.

| Mode | Packet bytes, baseline → final median | Prepare ms, baseline → final | Python peak bytes, baseline → final median |
| --- | ---: | ---: | ---: |
| full | 1,167,222 → 1,167,673 | 435.795 → 434.519 | 4,678,908 → 4,683,243 |
| selective | 121,287 → 74,856 | 198.206 → 204.594 | 3,668,436 → 3,866,238 |
| cached | 121,287 → 74,856 | 34.135 → 34.018 | 1,860,507 → 2,160,139 |

Current full original instruction bodies808,149B; selected median28,521.5B (secondary body reduction96.47%). Primary packet reduction93.5893%; baseline comparable-only diagnostic89.6089% is not a whole-cohort qualified result. Python allocation samples are separate from timing, exclude the preallocated corpus/source pool and are **not RSS or native heap**. Cached incremental peaks exclude the existing primed cache; separate prime peak median3,668,776→3,865,961B. Ranges, CPU, min/max trials, prime/current allocation and raw cumulative cache counts are retained in JSON/raw evidence. Timed-region cache-counter deltas were NOT_CAPTURED, so no exact warm hit rate is inferred.

Known18 final performance was separately measured once after the frozen fresh run: selective196.217→218.272ms and cached32.812→35.240ms. Different selected workloads and three trials do not establish statistical equivalence or a tolerated regression margin. Memory overhead increased; performance preservation is not declared. **Actual input/output/cache tokens remain UNAVAILABLE.**

## Tests, review and boundaries

- 132 source test methods PASS normally (2.078s) and optimized (1.963s); independent gold-blind reviewer132 normal (1.990s) and optimized (1.948s) PASS on unchanged18-path source fingerprint. Focused RED/GREEN evidence covers multi-intent/root priorities, framework/language stacks, explicit required IDs and indirect dependencies, missing/cyclic/disabled inputs, bounded uncertainty, actual code/policy cache pinning, current getters and metrics edge cases.
- Four existing source CLI/context demo processes exit0 with empty stderr, normal and optimized. Fresh36/40 and old18/24 measurements completed with retained raw diagnostics. A successful runner exit means evidence collection completed; quality status remains FAIL.
- Independent review fixed clause-collapse, stale current getters, stale actual-helper identity, framework inheritance and React/TS/JS lineage before final blind execution. Final evidence review is recorded in JSON; its PASS is bounded to evidence integrity and honest reporting, not product-quality acceptance.
- Documentation/security workflow payloads, capability validator and diff checks PASS. YAML repository-validation and hosted CI NOT_RUN; no package installation or publication. Native FILE/SQLite/installed CLI/client tests remain unqualified and were not retried.
- Reference runtime/source/build-manifest/wheel/bootstrap/state hashes and C09 lifecycle owner are unchanged. The11 limitation records in the three canonical foundation files remain byte-identical; Seatbelt and FS-P03-B remain separately BLOCKED. No new dependency/runtime, large repository/environment copy, BP06, push or PR11 merge.

## Capability register and remaining scope

The [87-row register](capability-progress.csv) updates scope/evidence for UCF-001/012/052/082/083 only; no original ID, status, phase, platform or ECC promotion. Progress below uses original phase denominators; it is not a code-completion percentage. All six original integrated BP05 criteria remain PARTIAL,0/6 full PASS.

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

The finite purpose/domain rules and curated profiles still misclassify unfamiliar formulations and leave root/agent requirements uncovered; selected-root closure and byte integrity cannot repair an unrecognized root. The current selector is not ready as an autonomous completeness gate. Next technical work should make unresolved requirement coverage and positive exclusion evidence explicit, using these revealed cases as regression data and a new preregistered unseen cohort for later acceptance. Do not silently widen gold, truncate instruction bodies or repeat trials until passing. No additional benchmark tuning was performed after reveal.

## Reproducibility and retention

Final code/policy/test/corpus freeze: `31527c44a98aae6f10015d0d82cef4cfc2740b46c118da8fb25efaf35d9d1fa3` (18 paths). Fresh gold: `27d9523e0a84b7fd4b78090f66c124bbcd79b7e0130fdd0a6dbbebc30d753bc6`. Preregistered protocol: `a37ac3c9a6c5a1a845b052a46b935c8165535e6f65a8d22a54f9631a14c0a612`; independent metric engine: `698dfcbc9362839ab62899b28e1999beb8e7310d3f56a8f0ea7109f1062f948d`. Exact per-file hashes, raw evidence pins and receipts are in JSON.

The independent synthetic tasks/gold, original licensed corpus bodies, small source snapshots and raw transcripts are retained locally as ignored evidence. This numeric public report alone is not a self-contained reproduction fixture. No corpus licensing closure or redistribution of quarantined material is claimed. [Pinned public corpus/notices](../legal/bp05-benchmark-notices.md) remain unchanged. Disk observations and KEEP retention accounting are recorded in JSON; unrelated host free-space movement is not attributed to this work.

Used development skills: research-first, TDD, Python performance and efficient execution. Source instruction integrity was renewed; native effective discovery/delivery remains unconfirmed.

Final independent code/report review: **PASS in the bounded evidence scope**, not
selector-quality acceptance. Reviewed28-file fingerprint
`556f069e300ab9c3faddff94e3798cab4db3836b317d293c65eccbd06a6ceff3`;
source18 fingerprint remains unchanged. A distinct independent gold/evaluation
review also PASSes arithmetic, pins and honest gate accounting. Only these two
reports received final editorial/receipt/check/disk metadata updates afterwards;
final hashes are retained externally to avoid a self-referential receipt.
Blind separation is procedural on a shared filesystem. Raw benchmark evidence
omits complete selected-allowed ID lists/payloads, so independent offline replay
and regrading are limited to engine/counts/pins and conservative coupled omission
bounds; the receipt helper is not qualified under optimized Python. These limits
do not change the recorded FAIL or authorize another trial.
