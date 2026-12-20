# BP05 authoring08 — actual host-model selection and hybrid prototype

**PARTIAL. Working source prototype/tests PASS; required-skill recall100%; whole-stage exactness90% FAILs the95% target.** No source, model choices or gold changed after reveal. No full/native BP05 qualification.

## Working prototype and recommendation

Use the **hybrid** C08 facade: the existing task model recognizes requirements and chooses candidates; existing deterministic C04/C03/C08 mechanisms preserve explicit host requirements, declared dependencies, conservative action bounds and complete original pages. The [comparison and staged design](../development/bp05-hybrid-selection.md) covers rules, AI and hybrid, reuse of Codex/Agent Skills, pinned ECC/Superpowers and Aider mechanisms. No provider SDK, second required model, service, runtime rebuild or dependency is added.

[SelectionSession](../../src/arexon/cli/semantic.py) exports a complete paged inert catalog, accepts closed snapshot/revision/parent-bound proposals and retains host skill/agent/action requirements. Up to eight additive refinements preserve earlier requirement identities and selected context; LOW/unresolved items stop preparation for refinement or clarification. Current eligibility rejects drift/failure; old previews remain historical. Original instruction manifests/pages and typed-reference checks are reused. Static action coverage and model declarations are not live rights or semantic truth.

[Runnable source demo](../../examples/bp05_semantic.py): existing qualified Python with `-I -S -B examples/bp05_semantic.py`. It selects2of3skills,1of2agents and verifies6original pages. That demo uses a **synthetic proposal, model selection NOT_RUN**; the actual current-session comparison below is separate.

## Independent new comparison

A separate agent authored36newtasks/40stages across9families. Another reviewer checked source fit and novelty before outcomes. Source3files and unchanged rule18files were frozen before the implementer received task text and the83-entry metadata catalog. Gold remained hidden until all arms completed and end-integrity passed. The actual existing ROOT model selected once; its byte-identical frozen choices were reused in AI_HOST and HYBRID. No heuristic generator or simulated model substituted for them. Exact provider identity/counters remain unavailable; JSON alone cannot authenticate a model execution.

| Fresh mode | Rules | Actual AI host | Hybrid |
| --- | ---: | ---: | ---: |
| Complete preparations | 35/36 | 36/36 | 36/36 |
| Exact whole stages | 11/40 (27.5%) | 36/40 (90.0%) | 36/40 (90.0%) |
| Skill allowed-ID precision | 56.25% | 100.00% | 100.00% |
| Required-skill group recall | 53.06% | 100.00% | 100.00% |
| Skill mixed F1 | 54.61% | 100.00% | 100.00% |
| Missing required Skill groups | 23 | 0 | 0 |
| Missing required Agent groups | 4 | 0 | 0 |
| Missing required Source groups | 28 | 0 | 0 |

AI/HYBRID:49/49canonical required Skill groups,9/9Agent groups and98/98Source groups matched;50/50Skill selections allowed. Agent precision89.29%, mixed F194.34%; Source precision97.46%, mixed F198.71%. Mixed F1 combines allowed-ID precision and required-group recall, not a conventional single confusion matrix. Strict group-only scores/counts and task-union metrics are retained in [JSON](bp05-authoring-08.json).

Mandatory instructions and actual selected dependencies retained36/36; none of the required gold Sources were omitted. The model explicitly selected all declared prerequisites:50proposedSkill occurrences→50resolved, **zero closure additions**. Consequently AI and hybrid quality are identical here; this cohort does not demonstrate a closure-quality advantage. Separate synthetic negative controls show raw incomplete selections rejected and declared hybrid closure added.

| Family | Rules exact | AI / Hybrid exact |
| --- | ---: | ---: |
| architecture | 0/4 | 4/4 |
| code-audit | 3/4 | 4/4 |
| data-analysis | 0/4 | 4/4 |
| debugging | 0/4 | 4/4 |
| documentation | 0/4 | 2/4 |
| multi-stage | 0/8 | 6/8 |
| programming | 3/4 | 4/4 |
| project-management | 2/4 | 4/4 |
| testing | 3/4 | 4/4 |

## Four failures and remaining target

| Stage | Actual error |
| --- | --- |
| h08-022 phase-1 | Extra doc-updater agent/body while editing skill discovery metadata |
| h08-023 phase-1 | Extra doc-updater agent/body while reviewing changed skills |
| h08-035 phase-1 | Extra code-explorer agent/body while assigning investigations rather than performing exploration |
| h08-035 phase-2 | Locally exact; the same request contains the prior unallowed Source, so the unchanged request-union guard also rejects this stage |

These are three extra agent/Source occurrences across three tasks, not four extra bodies:11,337original body bytes and12,820canonical frame bytes. No Skill, Agent or Source requirement was omitted. The issue is agent purpose/scope and task-phase fit. Full95% acceptance needs at least38/40exact stages;36/40is **FAIL**. Do not repair these choices or narrow gold after feedback. Future work should require a distinct task-supported auxiliary-agent contribution and allow no auxiliary agent when the selected procedure suffices; preserve host-mandatory agents and validate changes on a genuinely new cohort.

## Context and full selection cost

| Measure | Rules | Actual AI host | Hybrid |
| --- | ---: | ---: |
| Median canonical client packet bytes | 73,974.0 | 67,887.5 | 67,887.5 |
| Prepare only, median ms | 200.423 | 181.504 | 185.902 |
| Cold boundary + prepare, median ms | 202.054 | 261.190 | 267.126 |
| Python traced peak bytes, median | 4,063,769 | 4,524,905 | 4,525,192 |

Full reference:1,167,673canonical packet bytes,808,149original body bytes. AI/HYBRID median packet reduction94.1861%, all36comparable pairs retained including incorrect choices; original body median23,166.5B. Rules has35/36complete pairs: its comparable-only93.6648% diagnostic is not a qualified whole-cohort result. Size no longer overrides completeness or exact-stage quality.

Actual ROOT input-read→immutable-capture elapsed **266.801s for the complete36-task batch**, including tool, reading and serialization overhead; it is not pure provider inference or invented per-case latency. The catalog58,058B is already **inside** the73,366B request; proposal11,995B. The same choice set is shared once across AI/hybrid. Request+proposal+one logical delivery per task is a scoped2,527,877B artifact proxy, not total provider traffic or tokens. Two initial displays truncated before complete bounded rereads; additional rendering/tool/provider overhead is UNAVAILABLE, not zero. Exact provider model ID, inference/billable call count, input/output/cache tokens and monetary cost are **UNAVAILABLE**. Framework provider API requests:0. Existing-session inference is not claimed free.

Local measurements use three untraced preparation trials, including all metadata continuation pages; fixture setup is excluded and boundary/Session/proposal costs are recorded separately. Cold median202→267ms increases despite lower prepare-only time; do not hide that setup overhead or claim statistical equivalence/superiority. Model wall is separate from these repeated local timings. Memory is separate Python traced allocation, excludes the existing corpus pool, and is not RSS/native heap. Cached incremental allocation excludes the primed cache; separate prime data is retained.

Cached prepare medians:32.920ms rules,44.800ms AI,44.645ms hybrid. AI/hybrid plan/selection/byte/quality equality36/36PASS; rules35verified+1unprimable request leaves its whole-cohort cache/identity gate unqualified. Timed before/after and cumulative host counters are retained; they are C08 cache observations, not native model token-cache hits. The cached setup+warm observation excludes priming and cannot be called a cold end-to-end time.

## Tests, reviews and preserved boundaries

- 150source methods PASS normal (2.354s) and optimized (2.438s); independent new18methods PASS normal (0.436s) and optimized (0.442s). P2 explicit packet requirements dropping was fixed with RED/GREEN evidence and independently reproduced. C08 relocation was separately import-tested; old18source comparator remains unchanged.
- Independent gold/source/novelty and neutral-method review PASS before model choices. New synthetic adapter preflight normal/-O PASS6original pages. Methodological fixes preserve all planned failures, strict bounded duplicate/nonfinite-safe input parsing and separate actual metadata from the scoring observation; not all abort paths have dynamic coverage.
- 111events/108arm-case records completed; collection exit0 means complete evidence collection, **not quality PASS**. Full stored actual IDs/records/frame hashes support offline regrading of214complete fresh/cached outputs and808reconstructed frames, without rerunning candidates or the model. Post-run finite-float telemetry reader correction changes derivation only; original raw/method/gold/model pins retained.
- The confidence HIGH field in the benchmark shim is fixed transport data, not a calibrated model confidence observation. LOW/unresolved stopping and additive revisions are separately synthetic-tested, not validated as real-model refinement by this one-shot cohort.
- Native FILE, SQLite, installed CLI, automated client/model integration, actual client receipt/application, YAML validation and hosted CI remain NOT_RUN in this package. The actual observed current-session cooperative choice is separate from that unqualified product adapter.
- Reference runtime/source/manifest/wheel/bootstrap/state hashes and C09 lifecycle owner unchanged; all11limitation records in three canonical files unchanged. Seatbelt and FS-P03-B separately BLOCKED with no retry. No dependency, rebuild, full repository/environment copy, publication, PR11 merge or BP06.

## Original capability accounting

Only UCF001/012/052/082/083 scope/evidence updated. All87IDs, original phases/statuses/platform/ECC allocations retained; no IMPLEMENTED/VERIFIED promotion. All6 original integrated BP05criteria remain PARTIAL,0/6full PASS; no code-completion percentage inferred. The [register](capability-progress.csv) derives these original phase denominators.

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

## Reproducibility limits

Source3fingerprint1448eb6c0176304ca458f77e224ebdacabb1e294ef5dad3acb315428803e87d7; unchanged rule18fingerprint31527c44a98aae6f10015d0d82cef4cfc2740b46c118da8fb25efaf35d9d1fa3. Gold0c62dc5ca20f4d858d8edf95c6f0b7b77416a4a8db66da6dc1f9470dd7fb4834; actual proposal30ee61f00dd1ad80ef0bae346a8af7e3f15987e0a24c4132dd07a417f075b44e. Exact source/protocol/metric/raw/evidence pins are in JSON.

Task/gold/raw/reference artifacts and original licensed corpus remain ignored local evidence; public numeric summaries alone are not a self-contained reproduction fixture. Same broad ROOT context, source-independent tasks and32explicit-ID bounds are disclosed; rule legacy retrieval hints have different semantics, so no matched-budget or isolated-inference claim. No population-wide competence, downstream task correctness or comparison against native Codex/ECC product performance is established. Source-only instruction integrity is confirmed; native effective discovery/delivery remains unconfirmed.

Used skills: research-first, TDD, efficient execution and openai-docs; independent review uses code-review. Retain all unique source/gold/model/raw/legal/rollback evidence as KEEP; no cleanup authorization.

Final independent public-report review: **PASS in the bounded evidence scope**,
reviewed30-file fingerprint
`7625a2bdb72dcbf20c3b0a8420bb386a21872a4f26c2afb2e5138b8658a23c00`.
A separate independent reviewer reconstructed all214complete observations and808
frame hashes, checked39,622typed references/734manifest links, and confirmed the
final derived delta without model, candidate or preparation reruns. Reviewed final
aggregate52271fc2dd461e683a37a82c3a5b7474973c02e90bdc4dccb58cb27351513872;
derivation receiptb10e73c24b99d9cbe880eaf78350b99ab676ec283369f526b3dca1d991744eac.
Only these two reports received final receipt/check/editorial updates afterwards;
final hashes are retained externally. Evidence review PASS does not change the
90%exact-stage FAIL or qualify native/provider/rights/generalization scope.
