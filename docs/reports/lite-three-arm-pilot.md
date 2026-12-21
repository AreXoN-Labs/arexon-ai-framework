# Lite three-arm pilot

**PARTIAL.** The three authorized sessions ran on December 21, 2026. All
three completed the same defect repair and passed all three predeclared
quality checks. The host prevented the Lite MCP request from receiving an
interactive approval in non-interactive Codex. The resulting row measures
completion after cancellation, so it cannot establish Lite's performance
with guidance.

## Conditions and measurements

The pilot used the [frozen protocol](../planning/lite-pre-release-benchmark.md)
at source revision 3e4feba9984904670770be5be6b4a867ee2625fa. All three
distinct fixture roots started with the same Python source, task prompt and
mandatory instructions. Native records show Codex CLI 0.179.0,
gpt-6.1-sol, high reasoning and a restricted-network workspace-write
sandbox in all three sessions. The effective approval policy was
on-request. Settings and the mandatory instruction frame matched after
normalizing the expected workspace path differences. The raw instruction
hashes differed, so this is not an exact-hash matched qualification of the
three treatments.

ECC was the private, pinned optional-guidance profile from ECC 2.2.3
(c05b2d6614f62f6db0047669aa4eefb223d478f9), with scope limited
to original instructions. The session read the selected Python guidance body. The Lite arm used the installed a10 candidate
0.1.0a10.dev0+g8eda4013d72c, registered only for the isolated process.

| Arm | Root total tokens | Uncached input | Cached input | Output | Client wall time | Setup-inclusive wall time | Quality |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Native Codex | 169,093 | 20,724 | 146,738 | 1,631 | 45.88 s | 47.25 s | 3/3 |
| Codex + ECC guidance | 183,024 | 25,607 | 155,754 | 1,663 | 70.72 s | 71.56 s | 3/3 |
| Codex + Lite with cancelled request | 135,911 | 18,468 | 115,923 | 1,520 | 46.44 s | 49.70 s | 3/3 |
| Total | 488,028 | 64,799 | 418,415 | 4,814 | 163.03 s | 168.50 s | |

Quality means baseline failure reproduced, hidden behavior vectors and
preserved input, explicit rejection of invalid input, and no unrelated
edits. The independent deterministic fixture grader ran outside the model
session. Setup-inclusive time adds measured preparation and fixture grading
to client elapsed time. It excludes operator delays between sessions.
Root token counters include cached input. The table covers native root
telemetry, with billing and child counters outside its scope.

All three logs record five successful shell command executions. The Lite
session records one cancelled MCP request. Two notices per arm report the
same ignored user configuration key, with no failed shell command or
incomplete task. Model retries were not observed; this does not exclude
provider-side retries. Memory retrieval and an executed agent workflow
were not observed.

## Diagnosis

Common instruction reads returned roughly 24 KB of shell output per arm
during the main instruction read. Native Codex and ECC also performed an
initial read of the global instructions. ECC returned the selected 16,914
byte skill body in an additional tool result. Its root total was 8.2%
higher and its client time 54.1% higher than the native arm in this one
task. The extra content is observed; token and time differences cannot
be assigned to it alone. Cache state, request count and the chosen
execution sequence also differ.

The Lite request reached Codex's permission boundary and was cancelled
before dispatch. In Codex CLI 0.179.0, `exec` resolves the MCP approval
elicitation as `Cancel` with reason `NonInteractive`. The core maps this
reason to the message recorded in the native execution trace and skips
server dispatch. No guidance bytes reached the model from that call.
See the [versioned exec request handler](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/lib.rs#L2526-L2541)
and [core tool handling](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/mcp_tool_call.rs). In a separate
offline stdio probe, the same admitted server returned a 9,310 byte SMART
packet with no optional skills. The request took about 0.16 s after
initialization, and initialization plus request took about 2.06 s in that
probe. This distinguishes working guidance generation from client approval.
The offline result does not fill the missing treatment.

This evidence does not justify a runtime optimization or a change to
mandatory discovery or approval rules. The [interactive retry procedure](../planning/lite-pre-release-benchmark.md#interactive-retry-after-exec-cancellation)
describes the native approval path. The full 24-session run is **NOT_RUN**.

## Interactive follow-up

On December 21, the three configurations completed the same isolated repair
in Codex CLI 0.179.0 with gpt-6.1-sol, high reasoning, workspace-write without
network access and manual native approval. All arms passed the three fixed
checks. The ECC arm read the pinned Python skill body. Lite returned a SMART
packet after a one-time operator approval. The native tool result and the
session's model-history output contained the same 9,310-byte guidance text.

| Arm | Root total tokens | Uncached input | Cached input | Output | Setup-inclusive wall time | Native tool requests |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Native Codex | 149,919 | 33,747 | 114,680 | 1,492 | 42.02 s | 4 |
| Codex + ECC guidance | 188,222 | 36,803 | 149,684 | 1,735 | 52.75 s | 5 |
| Codex + Lite with successful MCP | 264,997 | 37,834 | 225,135 | 2,028 | 145.86 s | 7 |

The native MCP execution took 169 ms. The interval from the approval prompt to
the operator's confirmation key was 91.31 s. The Lite wall time minus that
observed interval was 54.55 s. Relative to the native arm, Lite requested an
additional exploratory command, the guidance path with its native wait, and
distributed the local checks differently. The call counts, model behavior and
cache totals do not identify per-tool or causal token cost. The previous Exec
Lite row had a cancelled request and no model-delivered guidance. It remains
a separately labeled observation.

The packet contained five applicable mandatory rules and one project-scoped
quality instruction. It contained no advisory skill, agent or recommended
rule. The previous selector reserved LIGHT mainly for text-only work, so it
returned SMART for the one-file behavior change. Project and platform priority
and the lack of new permissions recurred in the packet. Its rule front matter
and provenance described resources without adding task actions. The candidate
keeps the rule bodies and original catalog intact, and projects the operational
sections into Codex MCP responses. Shared scope and the need for task evidence of rule effectiveness are stated once.

## Offline candidate comparison

These are local adapter measurements on macOS arm64 with CPython 3.14.11 and
identical request inputs. Byte counts cover the complete text returned for the
MCP path, including the mode header. With two warm-up requests, each median
summarizes 15 measured preparation calls over the same types of fixture.

| Request | Before | Candidate | Text bytes before → candidate | Delivered frames | Preparation median before → candidate |
| --- | --- | --- | ---: | ---: | ---: |
| Pilot repair | SMART | LIGHT | 9,310 → 7,324 | 6 → 6 | 97.57 → 99.97 ms |
| Independent one-file repair | SMART | LIGHT | 9,310 → 7,324 | 6 → 6 | 96.67 → 99.91 ms |
| SQLite contention | SMART | SMART | 12,380 → 10,826 | 8 → 8 | 104.36 → 106.80 ms |
| Schema migration | DEEP | DEEP | 13,599 → 12,045 | 9 → 9 | 105.75 → 105.90 ms |
| Expanded schema migration | DEEP | DEEP | 17,983 → 16,429 | 12 → 12 | 116.34 → 116.56 ms |

The mandatory selections and original body digests matched across the five
requests. Specialist roots and expanded advisory selection were preserved.
Preparation time showed no speedup in this sample. The 21.3% smaller pilot
packet is a local context measurement. Model quality, session tokens and
runtime with the candidate are **NOT_RUN**. Skipping optional work for a
routine task is a documented client behavior choice and has no measured
candidate adherence or savings yet.


## Natural use in the scoped candidate screen

The later screen used Codex CLI 0.179.0 with the same model and high reasoning
throughout. Nine completed sessions covered a simple repair and a two-session
SQLite continuation. The candidate's MCP namespace was present as deferred in
the three Lite sessions. None issued an AreXoN MCP request. The simple job passed
3/3 checks in every arm. All arms received the same handoff route and current
source files for the continuation and passed 12/12 checks.

| Workload and arm | Total tokens | Uncached input | Cached input | Output | Task wall time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Simple, native | 189,684 | 34,097 | 153,786 | 1,801 | 45.59 s |
| Simple, ECC | 199,979 | 39,716 | 158,458 | 1,805 | 51.17 s |
| Simple, Lite unused | 233,819 | 37,895 | 194,036 | 1,888 | 51.73 s |
| Continuation, native | 348,385 | 59,729 | 283,187 | 5,469 | 137.51 s |
| Continuation, ECC | 656,304 | 98,068 | 552,360 | 5,876 | 146.33 s |
| Continuation, Lite unused | 339,962 | 70,116 | 265,531 | 4,315 | 107.03 s |

The continuation metrics sum the pair of sessions in each arm. The Lite
simple session explicitly found the namespace listing and continued natively.
The Lite continuation read ordinary handoff notes plus both authoritative
decision files. The deferred namespace preview capped the older server description at
250 characters including the truncation suffix. It mentioned guidance and cut off the memory
cue even in the two memory-enabled sessions. This identifies a visibility
defect. The traces do not identify why the model declined to call a tool or
what it would do with a different preview. Compare the pinned client
[preview rendering](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/context/world_state/tools.rs#L105-L130).

The description now introduces the source-checked resumption use case when
memory is enabled. Routine work remains native. Separate per-fact citations
keep independent facts current after an unrelated allowed source changes.
The [pre-release protocol](../planning/lite-pre-release-benchmark.md#separate-the-four-evidence-lanes)
keeps natural use, controlled feature tests, comparative memory evidence,
and loaded-but-unused overhead distinct.

## Controlled cited-memory proof

On macOS arm64, one new Codex CLI 0.179.0 thread used GPT-6.1 Sol with high
reasoning and the isolated
[`f72094e` candidate](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/f72094e5b0b5b0e106f87a9a7a801e4fb0b53db9).
After a native approval prompt, the single `recall_many` response appeared
byte-for-byte in the model history. The final answer used the current
synthetic decision, cited its source, and marked the prior decision
`STALE`. The retired fact's content was absent. Source and memory files
kept their original hashes. Independent review confirmed the trace and
the final response.

| Measure | Observed value |
| --- | ---: |
| Text delivered through MCP | 1,341 bytes |
| Root session tokens | 123,655 |
| Uncached input | 35,912 |
| Cached input | 87,094 |
| Output | 649 |
| Native task wall time | 26.838 s |
| Operator time at the approval prompt | 5.021 s |
| MCP tool duration | 11.06 ms |

The token counts cover the whole task. This test explicitly requested the
memory operation. It verifies source-cited recovery and stale-fact suppression
on the controlled task. Natural adoption and comparative token or task-speed
effects remain unmeasured. The
[additional BP04 matrix](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50771898388)
passed all five hosted jobs at the candidate revision. This covers the hosted
test scope. It does not extend the native model or clean-install findings to
other platforms.
