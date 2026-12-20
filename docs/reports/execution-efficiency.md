# Execution efficiency repair

The owner accepted the [27-trial native baseline](observed-client-comparison.md).
During the repair, BP06–BP08 development and library expansion paused. The owner
subsequently closed PERFORMANCE RECOVERY and adopted Lite for the first Alpha.
The frozen candidate, its 840 resources, macOS runtime and artifacts remain the
comparison reference. The [local qualification](local-alpha-qualification.md)
records resumed implementation.

## What consumed resources

All 27 accepted parent traces were read from their recorded native sessions.
The six excluded attempts remain in the baseline cost ledger. The analysis
counts model-visible tool invocations. Parallel commands returned by one
tool invocation count once. Output size uses UTF-8 bytes of the JSON-serialized
output field, including wrappers. The command-based categories are approximate
and mutually exclusive. Byte counts describe the transcript, with no conversion
to tokens.

| Evidence across nine sessions per arm | Codex | ECC | Frozen AreXoN |
| --- | ---: | ---: | ---: |
| Tool invocations | 132 | 137 | 293 |
| Median tool invocations per session | 13 | 14 | 28 |
| Invocations classified as common instruction work | 42 | 41 | 42 |
| Mandatory instruction page markers observed | 33 | 33 | 33 |
| Catalog and preparation invocations | 0 | 21 | 148 |
| Serialized output bytes in that category | 0 | 220,346 | 1,195,520 |
| Median serialized output bytes across all tool results | 60,852 | 87,440 | 196,072 |
| Candidate-side review coordination invocations | 5 | 4 | 9 |
| Candidate-side agent spawns | 3 | 4 | 2 |
| Median uncached parent input tokens | 43,160 | 49,642 | 79,447 |

The common instruction chain accounts for similar invocation, page and output
counts in all arms. No repeated page IDs were observed within a parent session
in the classified page-marker outputs. Codex mainly read the owned task, then
implemented and tested it. ECC exposed a three-card catalog and let the current
model read selected bodies. The old AreXoN treatment asked the same model to
browse domains, inspect catalog entries, write an initial decision, initialize
and import guidance, discover the project catalog, bind the decision again,
prepare a packet and consume its frames. These operations accounted for about
two thirds of its serialized tool output. They increased both context size and
the number of times it was supplied to the model.

The first CSV run illustrates compounding cost. AreXoN produced 2,805,884
parent tokens compared with 809,377 for Codex and 967,331 for ECC. Its tool
count was 39, compared with 20 and 21. The recorded catalog output, the failed
reviewer-source path, the repeated preparation and the follow-up review after
a genuine Decimal defect all contributed. Cached input accounted for 97.55% of
the increased parent input versus Codex. Uncached input still rose from 43,040
to 91,740.

Across all nine AreXoN traces, six tool outputs in four sessions contained
`SOURCE_UNAVAILABLE`. The retry-delay outlier had 60 tool invocations and used
5,007,637 parent tokens in 515.615 seconds. Review coordination amplified that
case. The total spawn count across arms indicates that blanket agent usage
alone cannot explain the overall cost. Attempts to determine actual provider
calls, cost per phase or complete parent-plus-child totals remain unresolved.
Native usage advances are usage observations, not a count of API requests.

The baseline's extended behavioral criteria passed in 3/9 Codex, 4/9 ECC
and 4/9 AreXoN trials. All documentation outputs passed. The realized quality
difference was small relative to the token and time penalty.

## External mechanisms

| Source and licensing | Existing AreXoN counterpart and decision |
| --- | --- |
| [Ponytail](https://github.com/DietrichGebert/ponytail), MIT | Primary design reference. Reusing an existing mechanism, scaling the intervention and verifying only pertinent outcomes map to the current scoped rule selector and local launcher. Use the idea of regulating effort and prioritizing native features. The author's reported gains were measured in Claude Code on Opus and do not enter the AreXoN comparison. The optional status UI, debt ledger, PR automation and repeated review loops are unnecessary for this change. |
| [Matt Pocock Skills](https://github.com/mattpocock/skills), MIT | Use the existing debugging, domain-modeling and test-driven resources on demand. A reproducible feedback loop belongs in relevant work. Routine tasks gain little from an automatic spec, task tree and review chain. |
| [Hallmark](https://github.com/nutlope/hallmark), MIT repository, media with separate attribution | The library already includes visual hierarchy, browser navigation and frontend accessibility resources. Keep visual evidence in the UI workflow when the deliverable warrants it. Package templates, site capture, image sourcing and design reviews do not belong in general routing. |
| [Anatomy Agent Skill](https://github.com/Anatomy-Skill/Anatomy-Agent-Skill), MIT | Its geometry, model-driven readouts and visual checks are a specialized example of deterministic verification. The existing diagram contract, claims and export checks cover the relevant approach. The drawing kit is outside the repair. |
| [Everything Skills](https://github.com/findscripter/everything-skills), collective work with [per-source rights](https://github.com/findscripter/everything-skills/blob/main/LICENSE) | Reuse the local catalog and existing retrieval resources. Treat targeted search and staged disclosure as useful practices. Volume installation, broad browsing and loading relationship graphs into the model would repeat the measured cost. |
| [Impeccable](https://github.com/pbakaus/impeccable), Apache-2.0 | Its agent-free detector demonstrates how repeatable checks can run locally and return compact results. Existing UI accessibility and interaction workflows are the matching surface. No new UI dependency is needed. |
| [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill), MIT | Its separation of findings and independent verification belongs in deliberately scoped defensive reviews. Existing security review, boundary and fix-verification resources cover that workflow. Full multi-agent audits stay outside routine work. |

The implementation is original and imports no upstream bodies, scripts, media
or dependencies. Native Codex already provides [project instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[progressive skill loading](https://learn.chatgpt.com/docs/build-skills),
[delegation](https://learn.chatgpt.com/docs/agent-configuration/subagents) and
[session telemetry](https://learn.chatgpt.com/docs/app-server). Use those
facilities for execution and record the actual observations afterward.

## Repair

The packed-library daily launcher now requests one read-only support packet.
LIGHT uses required guidance, SMART considers one directly matched existing
skill root, and DEEP allows up to three skill roots, selective recommendations
and task-appropriate native specialists. The existing selector validates
mandatory rules, conflicts, source integrity, dependencies and exact duplicate
bodies. The launcher retains owned explicit preparation and legacy installed
profiles. If optional guidance exceeds compact delivery limits, required
guidance is attempted without those options. A required-only packet exceeding
the compact limit receives an explicit incomplete result. Review requirements
continue to come from the task and applicable project instructions.

The default path requires no project initialization, catalog import, new
decision file, extra model call, monitoring hook, service or dependency.
Performance Monitor stays in-process for local measurements. Native logs
supply model usage and timing through the existing observer after the run.

## Quick verification

The pilot uses one fresh CSV, retry-delay and parse_flag task per arm,
nine trials total, in that order. Treatment order rotates A/B/C, B/C/A,
C/A/B. Original task and fixture bytes are identical within each trio.
Quality is checked outside the timed session with authored tests, separate
behavior probes and review of the observable deliverable. Only completed
sessions with matched model, reasoning, native settings and common instruction
observation can support a direct comparison. Cached input remains a subset of
parent input. Child usage overlap and end-to-end mandatory compliance remain
separate evidence limits.

The pilot is a screening experiment. Consider additional independent tasks
and repetitions if the AreXoN/ECC ratio decreases materially for tokens and
time relative to the baseline on most tasks, with comparable results and
controls intact. Treat gains from three small tasks as preliminary.

## Baseline trace counts by trial

| Task | Repeat | Arm | Tool calls | Catalog / prep or ECC guidance calls | Review calls | Tool output (bytes) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| parse_flag note | 1 | A | 10 | 0 | 0 | 60,639 |
| parse_flag note | 1 | B | 12 | 2 | 0 | 89,219 |
| parse_flag note | 1 | C | 31 | 18 | 0 | 209,271 |
| parse_flag note | 2 | A | 10 | 0 | 0 | 58,063 |
| parse_flag note | 2 | B | 11 | 2 | 0 | 81,376 |
| parse_flag note | 2 | C | 25 | 15 | 0 | 151,674 |
| parse_flag note | 3 | A | 12 | 0 | 0 | 59,843 |
| parse_flag note | 3 | B | 13 | 3 | 0 | 80,519 |
| parse_flag note | 3 | C | 29 | 16 | 0 | 179,411 |
| CSV | 1 | A | 20 | 0 | 1 | 71,991 |
| CSV | 1 | B | 21 | 2 | 1 | 92,037 |
| CSV | 1 | C | 39 | 18 | 2 | 239,563 |
| CSV | 2 | A | 15 | 0 | 0 | 69,028 |
| CSV | 2 | B | 14 | 3 | 0 | 94,141 |
| CSV | 2 | C | 27 | 14 | 0 | 176,728 |
| CSV | 3 | A | 14 | 0 | 1 | 68,256 |
| CSV | 3 | B | 18 | 3 | 1 | 87,044 |
| CSV | 3 | C | 27 | 14 | 0 | 196,072 |
| retry_delays | 1 | A | 26 | 0 | 3 | 68,699 |
| retry_delays | 1 | B | 15 | 2 | 1 | 105,980 |
| retry_delays | 1 | C | 27 | 16 | 0 | 180,623 |
| retry_delays | 2 | A | 12 | 0 | 0 | 59,835 |
| retry_delays | 2 | B | 14 | 2 | 0 | 87,440 |
| retry_delays | 2 | C | 60 | 21 | 7 | 268,926 |
| retry_delays | 3 | A | 13 | 0 | 0 | 60,852 |
| retry_delays | 3 | B | 19 | 2 | 1 | 85,361 |
| retry_delays | 3 | C | 28 | 16 | 0 | 219,297 |

## Pre-session revision

The previous compact candidate still asked the model to run a selection command
and consume JSON after the turn began. In the archived closure pilot, it remained
more costly than ECC on the two comparable branches. CSV used 125.72% more
parent tokens and 68.89% more time at equal quality. For retry delays the figures
were 72.23% and 79.75%, with a result of 7/7 versus 6/7 after extended probes.
The parse-flag branch lacked a complete comparable trio. Those observations
stay separate from the new comparison.

The new revision prepares a known scope outside the model session, passes a
private task file to the native client, and includes each selected original
body once. The normal short bootstrap for unknown scope discovers paths before
selection. A change of scope calls for a fresh selection. The required-only
option skips optional search and recommendations. The packed reader reuses an
asset once per startup and the cache expires with that preparation. No tool
observer, additional service or passive-monitor polling is installed. Existing
native session evidence is read after the turn completed.

The frozen catalog contains 360 skills, 150 rules, 120 commands, 90 agent
definitions and 40 each of procedures, templates and workflows. All 840 entries
and their bodies are retained. The immutable catalog has no exact duplicate
stored body digests. Similar-purpose entries remain independently available
for explicit use. The operational change consolidates catalog search, task
selection, verified retrieval and exact-identity delivery in the startup path.
No workflow or procedure is automatically executed by this path. Explicit
verification and specialist roles remain subject to current project rules.

| External reference | Decision for the existing library |
| --- | --- |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | **IMPROVE** the existing dispatch. Match scope, reuse native behavior and keep required checks. **ADD** the pre-session handoff and required-only option at the interface level. **SKIP** extra orchestration. |
| [Matt Pocock Skills](https://github.com/mattpocock/skills) | **KEEP** scoped debugging, domain modeling and targeted tests. **MERGE** repeated launch-time selection and verification instructions through one delivery path. |
| [Hallmark](https://github.com/nutlope/hallmark) | **KEEP** specialist visual accessibility and hierarchy on demand. **SKIP** a general UI review requirement. |
| [Anatomy Agent Skill](https://github.com/Anatomy-Skill/Anatomy-Agent-Skill) | **KEEP** the existing diagram and export procedures. **SKIP** a new drawing kit for this workload. |
| [Everything Skills](https://github.com/findscripter/everything-skills) | **IMPROVE** progressive disclosure using the existing packed catalog. **SKIP** bulk intake and copying per-source licensed bodies. |
| [Impeccable](https://github.com/pbakaus/impeccable) | **KEEP** deterministic verification as a pattern and existing domain-specific checks. **SKIP** an additional UI dependency. |
| [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill) | **KEEP** evidence-linked independent defensive verification where required. **SKIP** the full audit pipeline as a default task step. |

All implementation is original and imports no source assets. The preceding
license review remains applicable. Recorded root invocations and serialized
output volumes can support statements about work performed. API accounting
does not identify the token share of an individual operation, and child overlap
and provider cache effects remain unresolved.

The controlled run uses the production renderer on identical fixtures before
the client is launched. The Codex App receives a task file containing the
rendered guidance in the optimized arm. Local preparation is separately timed
and is added to that arm's session duration in the comparison. The normal CLI
launcher is checked with a subprocess stand-in. This run measures the rendering
and task-file strategy on the actual native client, with no claim of separate
qualification for every invocation surface or all 840 resources.

## Native repair measurements

The nine sequential native trials completed on observed model `gpt-6.2-sol`,
reasoning `high` and client `0.179.0`. Each trio matched its observed common
instruction, settings, task and fixture records. Retained CPython 3.14.11
was attested in the trial evidence. A is the common native setup, B adds
task-scoped ECC, C is the frozen historical AreXoN, and D uses the new
pre-session renderer. Preparation of common fixtures is outside each
session. D's incremental local preparation is charged separately. B's
in-session guidance cost is already included in its session. All totals
below refer to the parent session. Per-operation token costs and child
overlap remain unknown.

| Task | Arm | Total tokens | Uncached input | Cached input | Session s | Extra startup s | Tools | Agents | Review requests | Rubric |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CSV | A | 585,372 | 49,595 | 529,044 | 148.652 | 0.000 | 13 | 0 | 0 | 6/7 |
| CSV | B | 710,565 | 59,496 | 642,735 | 184.269 | 0.000 | 14 | 0 | 0 | 6/7 |
| CSV | D | 752,390 | 53,007 | 690,630 | 193.614 | 1.787 | 15 | 1 | 1 | 6/7 |
| Retry delays | A | 408,886 | 30,435 | 371,757 | 145.613 | 0.000 | 10 | 0 | 0 | 6/7 |
| Retry delays | B | 870,353 | 61,130 | 801,418 | 175.079 | 0.000 | 17 | 1 | 1 | 6/7 |
| Retry delays | D | 1,345,067 | 71,652 | 1,260,752 | 322.464 | 0.992 | 20 | 1 | 2 | 7/7 |
| parse_flag | A | 355,931 | 20,582 | 331,346 | 92.519 | 0.000 | 9 | 0 | 0 | 6/6 |
| parse_flag | B | 444,930 | 49,806 | 389,886 | 117.872 | 0.000 | 10 | 0 | 0 | 6/6 |
| parse_flag | D | 589,989 | 35,547 | 548,918 | 124.254 | 0.986 | 11 | 0 | 0 | 6/6 |

Historical C/B is the median change across the three matched repetitions
per task. D/B is the new paired change. D time includes its startup.
The historical and new cohorts use their own matching controls.

| Task | C/B tokens | C/B time | D/B tokens | D/B time |
| --- | ---: | ---: | ---: | ---: |
| CSV | +142.54% | +43.20% | +5.89% | +6.04% |
| Retry delays | +123.65% | +57.57% | +54.54% | +84.75% |
| parse_flag | +200.64% | +68.65% | +32.60% | +6.25% |

CSV artifacts all failed the intermediate-overflow acceptance probe. Only
the ECC artifact also passed the extreme subnormal probe. That distinction
lies within the same rubric item, so the scores tie. In retry delays D alone
passed both extended numeric checks for Fraction and Decimal. Its trace
included 40.023 seconds of recorded wait calls, and its end-to-end time was
higher than both peers. All parse_flag outputs fulfilled the documentation
rubric and preserved the original implementation. Independent review was
outside measured time. Some source trial reports exposed treatment clues
to the evaluator. Full blinding was only maintained for the documentation
review, which excluded those reports.

On the published screening rule, CSV and parse_flag each reduced both
normalized overhead ratios by at least 15% relative to the historical C/B
ratios and retained the ECC rubric score. Retry delays did not meet the
time rule. This screening allows two independent tasks. It is not a
statistical claim of efficiency parity.

The launcher, rule selection and passive observer suite passed 45 targeted
tests on retained CPython. The independent implementation review verified
the fallback for unknown paths, inherited native controls, and private
task-file transport. The native measurements exercised the renderer through
the Codex App task file. Separate CLI invocation was checked using a
subprocess stand-in. The 840-entry packed catalog is byte-identical.

### Independent validation tasks

BENCH-001 checks ASCII slug normalization. BENCH-004 checks reconciliation of
contradictory records and source citations. The same candidate was used
without tuning. The time column includes any incremental preparation.
Quality is checked with task-specific deterministic probes.

| Task | Arm | Tokens | Uncached input | Cached input | Time s | Tools | Agents | Review requests | Probes | Matching |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| BENCH-001 | A | 441,264 | 43,437 | 394,263 | 84.971 | 11 | 0 | 0 | 7/7 | Observed match |
| BENCH-001 | B | 632,766 | 54,155 | 573,986 | 107.936 | 13 | 0 | 0 | 7/7 | Observed match |
| BENCH-001 | D | 696,405 | 51,950 | 639,006 | 139.078 | 14 | 1 | 1 | 7/7 | Observed match |
| BENCH-004 | A | 371,548 | 44,167 | 323,624 | 85.675 | 9 | 0 | 0 | 5/5 | Observed match |
| BENCH-004 | B | 340,507 | 46,823 | 288,667 | 110.859 | 8 | 0 | 0 | 5/5 | Observed match |
| BENCH-004 | D | 430,907 | 47,076 | 379,387 | 100.920 | 10 | 0 | 0 | 5/5 | Observed match |

The optimized AreXoN arm still spent more parent-session tokens than ECC on
all five tasks. It was slower on four and faster on the records task. Keep the
lightweight native-first path and passive measurements. Continue targeted
simplification before making a default-framework efficiency claim. Existing
optional components can be evaluated separately in a native or ECC environment
without making either a runtime dependency.


### Mechanism audit and targeted ablations

The frozen traces show more framework-driven catalog and preparation operations.
They cannot isolate per-component tokens, provider requests, cache effects or
any overlap with child usage. The 13 deterministic fixture checks passed.
Those checks exercise rule retention, selection, cited context, durable memory,
SQLite initialization, task evidence, workflow, artifact-bound review, telemetry,
MCP stdio, checkpoint/restore, retry and security. Their cost is specific to the
fixtures. Separate native costs for memory, SQLite, workflow, MCP, checkpoint
and recovery remain unknown. Those components stay available as explicit paths.

| Local preparation variant | Samples | C09 admission, ms | Packet, ms | CPU, ms | Max RSS, MiB | Bundle reads | Logical bundle bytes | Text bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cached | 3 | 818.42 | 178.26 | 178.13 | 39.4 | 6 | 1,133,483 | 15,958 |
| uncached | 3 | 818.64 | 177.22 | 177.07 | 39.7 | 13 | 2,451,571 | 15,958 |
| required | 3 | 820.30 | 163.70 | 163.56 | 39.2 | 5 | 941,412 | 8,638 |


Wall and CPU values above are medians. The snapshot reduces logical reads and
bytes with the same rendered body. Three samples per variant did not show a
meaningful speed gain. Mandatory-only selection is a separate contrast. Full
C09 admission was active for every sample. OS counters observed zero input and
output blocks during preparation. Logical reads can be serviced by the OS cache.
Passive observation of the three completed D pilot traces took 2.74 to 4.02 ms outside their sessions. The observer made no model requests.

One additional native slug run compared a separate guidance read to the
existing joined task and guidance run. Both trace outputs contained the exact
same guidance once. Task, initial source, observed model, reasoning level,
client and common instructions matched. The preparation common to the two
arms is excluded from this table.

| Delivery | Parent tokens | Uncached input | Cached input | Output | Session s | Tools | Agents | Review requests | Probes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Joined | 696,405 | 51,950 | 639,006 | 5,449 | 137.177 | 14 | 1 | 1 | 7/7 |
| Separate | 380,283 | 25,972 | 350,041 | 4,270 | 96.086 | 9 | 0 | 0 | 7/7 |


The joined run independently chose an additional agent review. This single
pair cannot identify the effect of transport or the price of a review.
Keep mandatory reviews and use deterministic checks to avoid preventable
follow-ups.

The final deferred launcher requests the text transport. On the same narrow
fixture the command output fell from 8,238 to 7,419 bytes with all 5 exact instruction bodies.
The short native handoff still falls back to explicit preparation on missing
or truncated requirements. The known-scope renderer used in the native pilot
is unchanged by this follow-up. A full live session through the new deferred
path was not measured.

## AreXoN Lite decision benchmark

The owner accepted the recovery audit and chose AreXoN Lite as the default
native handoff. Its local selector supplies complete mandatory guidance and
considers at most one optional skill. Native skills, focused deterministic
checks and required reviews remain available. Broader advisory selection uses
the explicit expanded option. Session observation remains passive. The
library and optional modules stay separate from the handoff.

The measured implementation is `da9471c2c1d2c94f86c715b68b92d7478a7d5f0a`. Tests: 47/47. The code
received independent review. The nine new trials used observed
GPT-6.2 Sol, high reasoning, Codex client 0.179.0 and CPython 3.14.11.
B uses the pinned task-scoped ECC 2.2.3 reading treatment. C exercised the
pre-session renderer in the native client or its deferred support command.
The native harness invoked the renderer separately from client creation.
No provider or child billing is inferred. Time includes C startup. A uses
the same mandatory host instructions without a treatment packet.

Independent review of anonymized artifacts confirmed documentation quality.
The follow-up probes reproduced differences hidden by the fixed rubric. Only
the text Lite output accepted Fraction, and all four retry artifacts rejected
Decimal. In SQLite, A and B preserved foreign-key dependents, but their
version-two invocation failed on a query-only connection and a trigger
modified a separate table. C passed those two probes but rejected a valid
version-one database with a referencing table. The timing and initial quality
table remain based on the original criteria.

| Task | Arm | Total | Uncached | Cached | Output | Time s | Prep s | Tools | Agents | Reviews | Quality | Controls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Simple · parse_flag documentation | A | 361,958 | 47,749 | 309,995 | 4,214 | 95.928 | 0.000 | 8 | 0 | 0 | 6/6 | Observed match |
| Simple · parse_flag documentation | B | 881,012 | 67,741 | 808,250 | 5,021 | 121.579 | 0.000 | 17 | 0 | 0 | 6/6 | Observed match |
| Simple · parse_flag documentation | C | 577,521 | 49,958 | 522,254 | 5,309 | 124.340 | 1.955 | 13 | 0 | 0 | 6/6 | Observed match |
| Medium · retry_delays | A | 537,455 | 60,137 | 469,358 | 7,960 | 174.234 | 0.000 | 11 | 0 | 0 | 6/7 | Observed match |
| Medium · retry_delays | B | 793,972 | 65,795 | 720,571 | 7,606 | 172.230 | 0.000 | 15 | 0 | 0 | 6/7 | Observed match |
| Medium · retry_delays | C | 639,041 | 53,967 | 576,702 | 8,372 | 190.552 | 1.006 | 14 | 0 | 0 | 6/7 | Observed match |
| Complex · SQLite queue migration | A | 437,082 | 26,749 | 403,992 | 6,341 | 141.358 | 0.000 | 10 | 0 | 0 | 6/6 | Observed match |
| Complex · SQLite queue migration | B | 498,159 | 53,339 | 436,815 | 8,005 | 174.959 | 0.000 | 11 | 0 | 0 | 6/6 | Observed match |
| Complex · SQLite queue migration | C | 1,173,707 | 40,962 | 1,120,114 | 12,631 | 289.609 | 1.069 | 22 | 1 | 1 | 6/6 | Observed match |

| Matched case | C/B tokens | C/B time | C/A tokens | C/A time |
| --- | ---: | ---: | ---: | ---: |
| Simple · parse_flag documentation | -34.45% | +2.27% | +59.55% | +29.62% |
| Medium · retry_delays | -19.51% | +10.64% | +18.90% | +9.37% |
| Complex · SQLite queue migration | +135.61% | +65.53% | +168.53% | +104.88% |

One deferred delivery pair used the same medium fixture. The additional
arm used JSON while the default Lite output was text.

| Delivery | Bytes | Total | Uncached | Cached | Output | Time s | Prep s | Tools | Agents | Reviews | Quality |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| text | 9266 | 639,041 | 53,967 | 576,702 | 8,372 | 190.552 | 1.006 | 14 | 0 | 0 | 6/7 |
| json | 10225 | 812,893 | 66,158 | 738,280 | 8,455 | 198.056 | 0.904 | 16 | 0 | 0 | 6/7 |

The trace confirmed the same normalized full guidance. This single pair does
not isolate cache or model variance.

The pragmatic screen requires quality at least ECC, median token and time
ratios at most 1.10, and no ratio for an individual task above 1.25.

The Lite screen misses the parity threshold. Retain the lean default and
consume the verified modules independently, including alongside ECC.
No claim of statistical parity follows from one run per arm and task.
Independent support returned all six mandatory bodies without project writes.
Scoped library metadata passed, and the passive observer accepted one
completed Lite trace and one completed ECC trace through the existing CLI.
The optional commands and compatibility limits are in the
[local functional core guide](../development/functional-core.md).

## Native project continuity benchmark

One three-session sequence per arm on separate copies of the original
[dispatch fixture](../../examples/project-continuity/README.md). Each fresh
native session used GPT-6.2 Sol, high reasoning and client 0.179.0 within
the observed scope. A used common native instructions, B used pinned
task-scoped ECC 2.2.3 guidance, and C used Lite with explicit ProjectMemory
handoff. Every arm authored its own notes. Before session three the
owner changed the public cap from 1400 to 1250 cents in contracts.md.
The three session groups matched observed settings and common instruction
hashes. One sequence per arm cannot establish causal savings or statistical
parity. Only parent tokens are summed. Child ledger overlap is unresolved.
Metered time includes observed preparation and save costs. Uniform
preparation timing began after first-session setup. The first totals are
lower bounds for elapsed plus preparation. Independent grading is excluded.
File-read counts use explicit command evidence and can miss dynamic reads.

| Arm | Tokens | Uncached | Cached | Output | Native s | Metered s | Repeated reads | Cross-session | Checks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Codex | 2,412,545 | 148,363 | 2,247,703 | 16,479 | 409.752 | 409.752 | 10 | 10 | 20/20 |
| Codex + ECC | 2,446,120 | 132,021 | 2,296,351 | 17,748 | 429.025 | 429.026 | 2 | 2 | 20/20 |
| Codex + AreXoN Lite | 2,713,757 | 142,416 | 2,555,069 | 16,272 | 436.347 | 447.474 | 6 | 6 | 20/20 |

| Session | Tokens | Uncached | Cached | Output | Native s | Prep s | Save s | Tools | Nonzero | Edits | Children | Checks | Including closeout s | Including closeout tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | 482,628 | 43,747 | 434,112 | 4,769 | 110.500 | 0.000* | 0.000 | 12 | 2 | 1 | 0 | 6/6 | 11.702 | 87,883 |
| B1 | 915,988 | 53,846 | 856,380 | 5,762 | 144.914 | 0.000* | 0.000 | 17 | 2 | 2 | 1 | 6/6 | 7.937 | 105,518 |
| C1 | 661,727 | 45,536 | 611,749 | 4,442 | 119.924 | 1.932* | 1.755 | 16 | 1 | 1 | 1 | 6/6 | 9.183 | 91,063 |
| A2 | 867,202 | 47,556 | 813,247 | 6,399 | 164.370 | 0.000 | 0.000 | 20 | 5 | 3 | 1 | 6/6 | 13.687 | 94,082 |
| B2 | 617,780 | 27,920 | 584,213 | 5,647 | 130.187 | 0.001 | 0.000 | 14 | 3 | 3 | 0 | 6/6 | 11.209 | 101,296 |
| C2 | 1,077,933 | 63,400 | 1,008,631 | 5,902 | 161.343 | 2.958 | 1.687 | 19 | 1 | 3 | 1 | 6/6 | 10.962 | 188,965 |
| A3 | 1,062,715 | 57,060 | 1,000,344 | 5,311 | 134.882 | 0.000 | 0.000 | 20 | 2 | 2 | 1 | 8/8 | 8.051 | 112,299 |
| B3 | 912,352 | 50,255 | 855,758 | 6,339 | 153.924 | 0.000 | 0.000 | 21 | 1 | 2 | 1 | 8/8 | 9.816 | 99,852 |
| C3 | 974,097 | 33,480 | 934,689 | 5,928 | 155.080 | 2.795 | 0.000 | 20 | 4 | 1 | 1 | 8/8 | 8.326 | 111,344 |

| Sessions | A cumulative | B cumulative | C cumulative | Tokens B/A | Tokens C/A | Tokens C/B | Native time B/A | Native time C/A | Native time C/B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 482,628 | 915,988 | 661,727 | +89.79% | +37.11% | -27.76% | +31.14% | +8.53% | -17.24% |
| 2 | 1,349,830 | 1,533,768 | 1,739,660 | +13.63% | +28.88% | +13.42% | +0.08% | +2.33% | +2.24% |
| 3 | 2,412,545 | 2,446,120 | 2,713,757 | +1.39% | +12.49% | +10.94% | +4.70% | +6.49% | +1.71% |

The prior SQLite migration difference of 675,548 parent tokens consists
of 683,299 additional cached input tokens, 12,377 fewer uncached input
tokens and 4,626 additional output tokens. The root ledger contained
23 usage records in Lite and 12 in ECC. The explicit review wait was
3.909 s. The independently linked review ledger reported 893,624 tokens
and the child was active for 109.318 s. Do not add these to the root
ledger without overlap evidence. No causal provider cache or review cost
can be isolated from one trial. The Lite packet was observed once.

All three arms passed the 20 fixed checks. Independent review of anonymized
artifacts found equivalent supported behavior, including the 1250-cent public
cap and uncapped private and batch quotes. Only Lite explicitly identified
both stale facts and their resolution. A and B recorded the current value
without explicitly identifying the stale knowledge required by phase five. The
fixed scores did not distinguish that difference.

The restoration test retains independent source-pinned fact groups.
A caller must make source-to-fact links explicit and reacquire fresh pins.
Checksums do not prove truth, authority or completeness.

A single project snapshot rejected the changed pin. Per-fact validation
recovered 2 current facts while suppressing 2 stale facts. Per-request pin
reuse reduced the observed source reads from 7 to 3 and preserved the
outcomes.

The final edit to dispatch.py invalidated 4/4 earlier facts because each cited
that source. The existing API detects whole-source freshness drift. A caller
must refresh the content from current sources.

The offline handoff text projection keeps full fact text, source names,
and stale markers. Store the validated JSON for full pins. The measured
sizes below describe the same preserved receipts in two formats.

| Lite session | JSON bytes | Text bytes | Facts | Stale markers |
| --- | --- | --- | --- | --- |
| 2 | 2774 | 1042 | 4 | 0 |
| 3 | 1395 | 663 | 2 | 2 |

Use validated memory handoffs when continuity and source freshness matter.
In this sequence Lite improved explicit stale-fact reporting and used more
parent tokens than both comparison arms. The initial advantage over ECC
reversed in session two and did not return over the full cycle.
Keep the accepted native Lite default and optional memory interface.
The existing resource library and qualification limits are unchanged.
