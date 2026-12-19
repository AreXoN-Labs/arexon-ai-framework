# Execution efficiency repair

The owner accepted the [27-trial native baseline](observed-client-comparison.md).
BP06–BP08 development and library expansion are paused. The frozen benchmark
candidate, its 840 resources, the retained macOS runtime, and existing artifacts
remain the comparison reference. SM-01 applies to this repair.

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
