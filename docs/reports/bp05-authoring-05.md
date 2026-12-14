# BP05 authoring05 — selective context, cache and scalability

**Source implementation/tests/benchmark PASS; overall BP05 PARTIAL. Native and installed qualification remain separate.**

Exact instruction aliases now coalesce with mandatory OR and first-declaration order; conflicting identities/page parameters reject. Shared skill references load one Source once. Equal verified content across distinct Sources is reported while every source/manifest/scope remains. No higher-priority rule is silently discarded; semantic conflict resolution and native hierarchy completeness remain unimplemented. Explicit host source refresh and changed input/context invalidate cached preparation; unchanged immutable snapshots can be reused. Old retained packet objects remain historical, not current authority.

Existing C08 now exposes source `skills validate` and `agents plan` without instruction bytes or launch/install. Context views and these metadata commands support bound pagination. The first large baseline exposed the frozen128-record envelope limit; continuation now returns every required Instruction/manifest Artifact instead of omitting records. Cursor binds route, full request/plan, source generation and limit. Frozen record/schema/1MiB limits remain. [Usage and exact scopes](../development/bp05-mvp.md).

## Functional verification

93 methods PASS normally and under `-O` with preserved CPython3.14.11 `-I -S -B`:76 retained,17 new. New negatives cover conflicting aliases, required byte/descriptor absence, stale scope/source/context/cache, pagination routes/limits, atomic refresh, missing/drifted/orphan manifest records, counters and false raised-OK errors. Both earlier complete MVP demos still pass normal/-O. No new dependencies. Unchanged BP01–BP04/FS-P03-A native suites were not repeated. The original6 BP05 composite criteria remain6 PARTIAL/0 fully PASS; no code-completion percentage is inferred.

## Scalability results

The [reproducible source harness](../../examples/bp05_scalability.py) ran10/50/100/300/500 skills through the same C08 path: fresh full-library selection, fresh selective selection and primed selective selection. Each size has one inert agent, a known three-skill chain, shared instruction sources and an extra mandatory global instruction. All three modes at every size passed the independent selected-ID/source oracle and complete supplied transcript checks. Every collected metadata page must close its Instruction/manifest Artifact references, digests and lengths. Missing final JSONL completion is not PASS.

Three untraced preparation trials per mode, warm process, fixture/schema setup excluded. All metadata continuations are timed. Independent metadata and transcript verification run outside the clock/tracing region. Timing does not measure source acquisition, process startup or a model. Raw wall/CPU samples, min/max, source/fixture hashes and tracing observations are in [the machine-readable results](bp05-authoring-05.json).

| Skills | Full ms | Selective ms | Cached ms | Full packet bytes | Selective packet bytes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 24.635 | 20.102 | 4.892 | 40,155 | 23,489 |
| 50 | 87.021 | 50.426 | 8.708 | 165,469 | 24,857 |
| 100 | 160.917 | 85.886 | 13.498 | 322,020 | 26,567 |
| 300 | 544.920 | 239.484 | 31.941 | 948,421 | 33,407 |
| 500 | 1005.413 | 418.799 | 53.576 | 1,574,822 | 40,247 |

Packet bytes mean canonical context metadata plus canonical page frames, excluding separators/client framing. At500 skills, verified instruction content is821,248B full versus10,240B selective; selected packet metadata is28,443B. Full includes every skill; selective includes3 skills/1 agent/2 instructions, including the mandatory global rule. This is a declared synthetic workload and different delivered-content scope, not equal semantic task quality or a Codex/ECC comparison. Byte reduction is not measured token reduction.

| Skills | Full peak B | Selective peak B | Cached incremental peak B | Prime retained cache + output B |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 476,613 | 378,677 | 171,004 | 191,397 |
| 50 | 1,155,777 | 1,016,230 | 454,122 | 244,156 |
| 100 | 2,104,379 | 1,878,804 | 859,094 | 307,256 |
| 300 | 5,846,290 | 5,273,424 | 2,480,541 | 274,109 |
| 500 | 9,505,472 | 8,685,292 | 4,105,395 | 347,168 |

Each memory figure is a single separate Python-allocation trace. The entire synthetic raw source pool is already in RAM in every mode and is excluded from tracing; the cached incremental trace also excludes the already primed cache. Retained/current allocations include the cache plus collected output. Separate traced priming wall/peak/current values are preserved in JSON. These are not total RSS/native heap, avoided FILE I/O or whole-process memory savings. Traced timings include tracing overhead and are not mixed with the untraced medians.

## Measured implementation change

Profiling100 skills showed3 complete catalog validations per preparation; same-call internal reuse now needs2, preserving the public boundary and independent context composition checks. No imported PASS marker can skip validation. In a separate unchanged500-skill duplicates=False fixture, the identical single-command region measured the following medians (3 samples each); the core ContextPlan digest remained identical:

| Region | Before ms | After ms |
| --- | ---: | ---: |
| uncached | 569.972 | 390.176 |
| cached | 69.367 | 50.786 |

This is the observed whole patch with additional diagnostics, not a pure-function or hardware guarantee. Parsing/canonicalizing the complete supplied request still grows with catalog size, including cache hits; cache does not eliminate that boundary cost. The original baseline is not compared numerically with the duplicated-request scalability workload. Earlier exploratory failures and superseded oracle/timing versions are retained locally and excluded from final benchmark claims.

## Monitoring and remaining scope

Monitoring now covers instrumented wall/process CPU, available/selected skills and agents, request/unique instruction counts, actual input/output metadata size, verified selected content, cache hits/misses/invalidation reasons, request rejections and traced current/peak allocations. Available library-content bytes remain explicitly declared/unobserved; selected content can include Task data, so populations cannot be divided blindly. Native input/output/cache tokens remain null/UNAVAILABLE. Integrity, supplied completeness, current authority, native delivery and observed use stay separate.

Independent AI package review **PASS** on the17-path snapshot
`6e958d0297ea7151b90192752c4d471499d0117f0e14d1ebaebc84a5170bb123`
(SHA256 of compact sorted JSON mapping relative paths to file SHA256, before this
receipt-only finalization). The reviewer independently ran93 methods normal/-O,
verified all source/receipt hashes, raw accepted benchmark arithmetic/oracles,
register semantics and preserved limitations. It did not repeat the heavy benchmark.
Its tool transcript is distinct from author log receipts. Missing collected manifest
references and inclusion of the independent oracle in timed regions were corrected;
negative tests and the refreshed accepted benchmark confirm the final scope. No
remaining actionable finding in this bounded source package.

UCF-001/012/052 gain evidence; UCF-082/083 now record IN_PROGRESS/PARTIAL for explicitly authorized supplied-data deduplication and pinned dependency planning. Their original Alpha allocations/dependencies/full criteria remain. Semantic conflict/owner/native hierarchy resolution and general compatibility/rights/install admission are NOT_RUN. UCF-055/056 and BP06 recipe/gate/trust/review workflow capabilities were inspected but remain unstarted: snapshot refresh/null counters do not implement their full behavior. No BP06 or Alpha release.

All11 limitation records/removal criteria, the C09 installed allowlist and six protected runtime/source/build/state/bootstrap/wheel references are unchanged. Isolation and FS-P03-B remain separately BLOCKED with no retry. FILE/SQLite/installed CLI/native-client/platform integration is NOT_RUN in this slice. No runtime rebuild, binary/dependency download, full repository/environment copy, security/config change, publication or PR11 merge.

## 87-capability implementation snapshot

Original IDs/phases and platform/ECC axes are preserved; only082/083 gain bounded partial source status. Counts use each phase denominator, half-up to two decimals. No full capability closure is claimed.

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
