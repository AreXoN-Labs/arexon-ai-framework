# BP05 authoring06 — task-guided selection on public guidance

**Source behavior checks PASS; selection quality PARTIAL; overall BP05 PARTIAL.**

The source MVP now recommends skill roots and multiple inert agents per task stage, follows declared dependencies, prepares their complete supplied instruction bodies, retains mandatory guidance and exposes the stage trace through existing C08 context views. `context recommend` inspects metadata without instruction bytes. Version-bound advisory scope and a reusable metadata index are distinct from the exact-request context cache. No new dependency or installed payload. [Source usage](../development/bp05-mvp.md#task-guided-public-text-selection-source-only).

## Real corpus and frozen reference

The optional benchmark uses 66 skills and 17 agents: ECC pinned at `c05b2d6614f62f6db0047669aa4eefb223d478f9`, Superpowers at `2ce8aa15d05bd57213e6f746f953aafb7ded7a8b`. ECC text matches the earlier Stage01 inventory SHA256/Git blob/length; Superpowers has an explicit new source pin, not the historical Stage02 revision. Active original guidance is 805,852B. The 87 retained text files total 817,221B including two MIT licenses and two quarantined attributed files. Supabase-attributed postgres-patterns/database-reviewer are excluded. [Exact manifest](../../examples/selection-quality/corpus.json), [MIT notices](../legal/bp05-benchmark-notices.md). No full library, prompt corpus or runtime is republished here; no tool/model/hook declaration is adopted. This does not close FND-L05.

The [reference](../../examples/selection-quality/tasks.json) contains 18 authored tasks/24 stages in 9 families. Required alternatives/allowed choices and three host-curated dependency edges were independently reviewed and frozen before matching. Gold revision2 SHA256 is `172d9144fc1c536de0fdad2085f0fcc1eecc2894058b35b2878dc66d2c4f4208`. Candidate requests receive intent and source-grounded profile only, never gold/family/expected IDs. Both task splits were visible during authoring; profile tuning used these diagnostics. Results are in-sample, not blinded generalization, native qualification or observed downstream task quality. Root ceilings apply before dependency closure.

## Selection quality

| Task family | Exact stages | Wrong skill/agent choices | Missing groups | Extra delivered Sources | Extra bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| programming | 2/2 | 0 | 0 | 0 | 0 |
| debugging | 2/2 | 0 | 0 | 0 | 0 |
| code-audit | 1/2 | 1 | 0 | 1 | 3,605 |
| data-analysis | 1/2 | 1 | 0 | 1 | 12,034 |
| architecture | 2/2 | 0 | 0 | 0 | 0 |
| documentation | 1/2 | 1 | 0 | 1 | 15,308 |
| testing | 2/2 | 0 | 0 | 0 | 0 |
| project-management | 1/2 | 1 | 0 | 1 | 6,749 |
| multi-stage | 5/8 | 2 | 6 | 1 | 4,436 |

Selective and cached results match exactly:17/24 exact stages, 6 wrong Skills, 0 wrong Agents, 3 missing Skill groups and their3 missing Source groups. All 24 Agent requirements match this finite gold. There are 5 unnecessary Source loads across 18 tasks (42,132B); one extra stage-level procedure was already present for another task stage and adds no task-union bytes. Full loading has 0 missing groups but 1,868 wrong stage-level choices (1,502 Skills/366 Agents), 1,372 unnecessary task-union Source loads and 13,166,356 extra bytes summed over the 18 tasks. Full has 0/24 exact stages because irrelevant guidance counts as incorrect selection.

Remaining false choices: research-ops for code-audit02, database-migrations for data-analysis02, git-workflow for documentation02, regex-vs-llm-structured-text for project-management02, project-flow-ops in multi-stage01 documentation, and product-capability in multi-stage02 planning. Multi-stage02 also misses writing-plans and the python-testing→tdd-workflow chain. Lexical overlap/root ranking remains insufficient for these intents; the reference was not weakened to hide this. Mandatory boundary/notices are retained in every mode; closure of actually selected roots passes. That does not prove selection of every required root.

Historical exact-stage results progressed6→11→10→17 of 24. The regression came from an unsound query-term novelty heuristic that dropped a distinct required testing procedure; it was removed. Source-body deduplication remains separate. Earlier excess-Source accounting missed bodies outside stage traces: the final oracle compares **all actual task-union Sources**, and rejects stage traces not bound to actual context. A 30B injected extra-Source regression and phantom-stage negative exercise this boundary. Earlier excess metrics are superseded.

## Preparation measurements

Three untraced trials per mode; all typed metadata pages included. Corpus/schema setup is excluded. Independent typed-reference and full supplied-transcript checks run afterwards. Full-all is the same packet for every case and is timed once; selective figures below are the median across 18 per-case medians, with their range. JSON retains every raw wall/CPU sample, per-case sizes and separate trace/prime costs. The final execution has an exact pre-launch source receipt; earlier candidate timing is retained but excluded.

| Mode | Wall ms | Instruction content B | Context metadata B | Page frames B |
| --- | ---: | ---: | ---: | ---: |
| Full | 424.294 (416.845–437.151 trials) | 808,149 | 292,651 | 874,571 |
| selective | 191.905 (183.956–229.164 cases) | 31,206 median | 55,696 median | 34,309 median |
| cached | 31.641 (29.854–39.442 cases) | 31,206 median | 55,696 median | 34,309 median |

Full separate traced peak: 4,676,051B. Selective peak range: 3,598,987–3,752,828B; cached incremental: 1,858,617–1,862,343B. These are single separate Python-allocation traces, not RSS/native heap. The complete raw corpus is already in RAM in every mode and excluded. Cached incremental allocation excludes the primed cache; separate prime peak/current measurements include retained output. Traced timings include tracing overhead and are not mixed with untraced medians.

Different content populations and known omissions prevent a semantic-equivalence or model-quality comparison. Native input/output/cache tokens remain null/UNAVAILABLE; byte reduction is not measured token reduction. This compares Framework preparation modes, not clean Codex/ECC/AreXoN agent execution.

## Tests, review and boundaries

106 source methods PASS normally and under `-O` using the preserved CPython3.14.11 with `-I -S -B` (93 retained, 13 new). Both prior source demos PASS normal/-O. Tests include inert extraction, invalid/duplicate inputs, deterministic detached recommendations, wrong/missing/excess gold counts, multi-agent bindings and missing instruction descriptors, pinned applicability drift, action coverage, distinct-role preservation, metadata-only recommend/index reuse and detached monitor metrics. No unchanged expensive native BP01–BP04 or prior synthetic scalability rerun.

Independent AI review **PASS** on the25-path snapshot `f944db9da34369e4d2311326da005c405a371c87f23c5bc9c0a40fa00d819e0d` (SHA256 of compact sorted JSON mapping relative paths to file SHA256, before receipt-only finalization). The reviewer independently ran106 methods normal/-O, confirmed source/evidence hashes, final benchmark arithmetic,87-register scope, all3 limitation files/C09 and6 protected references,73 relative links and a bounded25-file private-path scan. The heavy benchmark was not repeated. The all-actual-source oracle finding is resolved; the editorial11-limitations/3-files wording is corrected here. This is not human GitHub approval, native/platform/install/full-rights qualification or generalization. Source correctness PASS coexists with measured selection PARTIAL. The observer never promotes imported quality results to authenticated receipts, permissions, native delivery or observed use.

UCF-001/012/052 gain staged selection/body evidence;082/083 gain bounded dedup/dependency quality evidence. Original phases, criteria and all other IDs remain. No Alpha release or BP06. All 6 original composite BP05 criteria remain PARTIAL/0 fully PASS; no code-completion percentage inferred. All 11 limitations in the 3 canonical files, C09 allowlist and 6 reference runtime/source/build/state/bootstrap/wheel hashes are unchanged. Isolation diagnostics and FS-P03-B remain separately BLOCKED with no retry. FILE/SQLite/installed CLI/native-client/platform integration remains NOT_RUN here. No publication or PR11 merge.

Local package evidence currently uses about 2.2 MB, including original text, superseded diagnostics and final raw measurements, without full repository/environment copies. Global free space is influenced by other processes; its before/after delta is not this package's allocation. No artifacts were deleted under an assumed retention policy.

Local existing documentation/security assertion payloads, relative file links, basic selected-file privacy/credential patterns, register validation and `git diff --check` PASS. Repository-validation YAML payload is NOT_RUN because PyYAML is absent; nothing was installed. Hosted CI was not executed. Instruction-source integrity is pinned for the three fully read pages; native session/managed discovery completeness remains unconfirmed.

## 87-capability implementation snapshot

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
