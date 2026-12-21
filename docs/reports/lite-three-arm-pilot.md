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
describes the native approval path and separates transport checks from a
completed model treatment. The retry and the 24-session run are **NOT_RUN**.
