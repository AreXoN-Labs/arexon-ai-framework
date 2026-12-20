# Lite efficiency evidence by mechanism

This evidence index supports the [Lite architecture](../architecture/arexon-lite.md).
It reuses the accepted trial traces, retained operational tests and local
measurements. Timings and byte counts apply to the stated fixtures.

## Measurement boundaries

UNKNOWN means the available evidence cannot attribute a measure to the
component. NOT_RUN means the check was unexecuted in the stated scope. A zero
is reported only when observed. Whole-stage CPU, memory and elapsed time
cannot be distributed among participating subsystems. This document makes no
token estimates from byte counts.

The historical preparation control measured three samples per variant.
With and without the snapshot cache, median packet time was 178.26 and
177.22 ms, median CPU time was 178.13 and 177.07 ms, and peak RSS was
39.4 and 39.7 MiB. The cache reduced bundle reads from 13 to six and logical
bundle bytes from 2,451,571 to 1,133,483. Both produced 15,958 context bytes.
The mandatory-only route produced 8,638 bytes with all required guidance.
The sample did not demonstrate a time benefit from the cache. [Preparation controls](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md#mechanism-audit-and-targeted-ablations)

## Component audit

Component-exclusive CPU, RSS and token counts are UNKNOWN unless explicitly
reported in the row. Parent-session tokens include other work.

| Mechanism | Measured or directly observed | Quality, reliability and remaining work |
| --- | --- | --- |
| Skill selection | Nine earlier AreXoN sessions made 148 catalog/preparation calls as a combined category. The current Lite route normally considers at most one optional root. Per-selector time, output bytes and token impact are UNKNOWN. | Retain deterministic local ranking and dependency checks. Keep default matches bounded and expand only for a named task. |
| Agent selection | The frozen comparison recorded two candidate-side AreXoN spawns over nine trials, versus three for Codex and four for ECC. The lightweight packet does not launch a native child. CPU, elapsed time and child token allocation are UNKNOWN. | Keep native delegation available for distinct work. Check actual native child relationships before attributing cost. |
| Required instructions | The frozen comparison observed 33 mandatory-page markers in each arm. The macOS App Server check received complete original mandated text in order and refused mutated, missing and truncated evidence. Per-frame CPU, elapsed time and tokens are UNKNOWN. | Preserve source precedence and exact delivery. Effective reader coverage and model adherence remain separate observations. |
| Context preparation | The historical cache control above reduced six versus 13 logical bundle reads with the same full packet size. The deferred text path measured 7,419 bytes versus 8,238 with the same five bodies in a separate fixture. | Retain narrower text transport and scoped caching. Recheck source identities when inputs or task scope change. Native timing and token attribution for the final deferred route are NOT_RUN. |
| Project memory | In the prior controlled batch, staging two cited sources took two reads, versus six with separate staging. Both variants performed two publication reads. A later local optimization eliminated three in-memory full serializations per warm refresh, preserving authorized file rereads. | Freshness, transitive invalidation and bounded retrieval preserve continuity. Publication compares generations. Provider costs and session-wide savings remain UNKNOWN. |
| MCP | macOS interactive Codex and App Server exercised real tool results, versioned validation outcomes and ordered instruction cases. Exclusive latency, wire attribution beyond fixture outputs and tokens are UNKNOWN. | Keep an explicitly trusted project registration, bounded responses and the independent native path. Distinguish availability from observed use. |
| Reviews | Historical candidate-side review coordination calls were 9 for earlier AreXoN, 5 for Codex and 4 for ECC over nine sessions each. The single joined/separate delivery pair differed in both review choices and tokens. Review-specific causal cost is UNKNOWN. | Preserve required and independent reviews. Prefer deterministic result checks for simple tasks. Avoid attributing overlapping child totals or provider billing. |
| Checkpoints | Deterministic fixtures exercised creation, restore and corruption rejection. Portable state does not carry current authority. Separate time, CPU, RSS, operations and tokens are UNKNOWN. | Keep checkpoint creation opt-in. Prefer recovery using existing evidence before adding a new checkpoint. Platform durability and power-loss validation remain open. |
| Resume | The historical continuity fixture recorded 10, 2 and 6 repeated project file reads for Codex, ECC and Lite respectively. All scored 20/20 on the fixed checks. One sequence per arm is insufficient for causal attribution. | Keep native thread resume and explicit cited-memory freshness distinct. Avoid replaying an uncertain native effect. |
| SQLite | Local product checks exercised exact CPython and SQLite versions, transaction boundaries, schema, ownership, backup and recovery. Per-component latency, CPU, RSS and I/O counts are UNKNOWN. | Keep SQLite optional for native tasks and enforce the minimum and platform namespace requirements. See the [product qualification candidate](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/21). |
| Telemetry | The passive historical pilot took 2.74–4.02 ms to observe three completed traces outside their sessions, with zero model calls. Native input, output, cache, role and MCP fields are observed only when present and supported. | Keep bounded reads, session role and unknowns. Counts for skills, reviews, retries or memory cannot be inferred solely from prompts, profile availability or whole-session usage. |
| Workflow | The frozen treatment performed explicit catalog setup and preparation in the main trace. Lite's normal handoff uses the native client with scoped support on demand. Exclusive latency, CPU, memory and tokens are UNKNOWN. | Use the explicit workflow path when durable task state is needed. Native work continues when optional support is unavailable. |
| Result validation | Deterministic suites, native receipts and independent artifact probes tested different properties. The historical SQLite case illustrates weaknesses missed by the fixed rubric. Exclusive validation cost and broad quality uplift are UNKNOWN. | Bind claims to observed evidence. Preserve fault and cancellation outcomes. Use focused native acceptance when deterministic checks cannot verify a result. |

[Original 27-trial observations](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/observed-client-comparison.md) · [Decision and continuity measurements](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md) · [Retained macOS scope](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/sm01-local-qualification.md) · [Local memory follow-up](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/23)

## Interpreting future comparisons

### Selected catalog materialization follow-up

On macOS arm64 with retained CPython 3.14.11, four sequential mandatory-rule
lookups against the 840-entry artifact were measured in four alternating
process batches, ten samples per batch (`a10` at `d0ab724`, changed source,
changed source, `a10`). Each run constructed a fresh catalog. Wall medians
including construction were 80.79 and 79.86 ms before the change, and 73.99
and 72.82 ms after. For the four materializations alone they were 21.31 and
21.00 ms before, and 17.60 and 17.31 ms after. Process CPU medians for the
combined path were 80.49 and 79.76 ms before and 73.94 and 72.77 ms after.
Peak process RSS was approximately 38 MiB in both arms. Four asset reads and
the exact fixture output digest were unchanged. Metadata row copies fell from
3,360 to four. Dependency existence, agent exclusion and asset digest checks
remain in force. Physical I/O and whole-task tokens were unmeasured.

A separate instrumented one-shot LIGHT receipt run at `d0ab724` put 1.80 s of
2.22 s inside the runtime fingerprint, including 7,726 file hashes in the
broader call. Profiling materially affects elapsed time and is reported only
to locate work. The exact runtime fingerprint and all mandatory checks are
preserved. These results establish a local component change and leave
whole-task time, cost and quality UNKNOWN. The next controlled comparison can
follow the [pre-release protocol](../planning/lite-pre-release-benchmark.md).

Control the native client, model, reasoning level, task, initial state and
quality criteria. Record actual client events, comparable elapsed time,
preparation overhead and source verification. Cache tokens belong to input
totals. Child and review ledgers can overlap, so sum only demonstrably
disjoint counters. If a stricter control is unavailable, keep the smaller
defensible claim.

In a separate 50-entry project catalog fixture, four alternating batches of
8 rule selections used the same installed library and interpreter. After the
change, two redundant project metadata snapshots were removed. The measured
copy count across the row lists containing project metadata fell from 1,040
to 940. The exact instruction packet digest was unchanged. Batch medians
ranged from 121.61–125.78 ms before and 121.29–122.39 ms after. These short
ranges overlap. File integrity checks and selected-body revalidation were
retained, and model usage was outside the experiment.

### Unchanged rule graph

On macOS arm64 with CPython 3.14.11, offline runs compared the installed
payload from `a1f4192` with that payload plus the two changed source modules
from `e10f32c`. Four alternating before/after/after/before process batches
took seven measured samples per mode. Each sample prepared the same packet
for its synthetic task and project.

| Mode | Wall-clock batch medians before (ms) | Wall-clock batch medians after (ms) | Packet bytes, identical |
| --- | ---: | ---: | ---: |
| LIGHT | 103.03–104.13 | 96.53–97.38 | 11,173 |
| SMART | 98.98–101.18 | 90.70–92.89 | 9,266 |
| DEEP | 99.25–104.47 | 92.94–93.77 | 10,098 |

Full catalog validations fell from three to two in each measured mode. The
prepared packets were byte-identical across the two arms. Changed graphs,
payload bounds and selected source checks keep their existing enforcement.
These are component measurements. Native client time, model tokens and
whole-task quality were outside the experiment.

The separate daily-local wheel `0.1.0a10.dev0+ge10f32cdfae7` passed
fresh isolated startup, nine installed MCP automation tests, five
installed rule tests and ownership-aware uninstall. The changed source
also passed 87 focused tests. These checks do not qualify public distribution.
