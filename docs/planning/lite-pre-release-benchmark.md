# Pre-release Lite comparison protocol

The [three-arm pilot](../reports/lite-three-arm-pilot.md) is **PARTIAL**.
The full run is **NOT_RUN** and requires separate approval before execution. It compares current qualified Codex support, not Claude Code.
Reuse the prior [comparison and continuity evidence](../architecture/codex-ecc-lite-comparison.md)
and its trace reader. Freeze artifact and input manifests before scheduling.

## Seven scenarios

| Scenario | Isolated fixture and task | Fixed criteria |
| --- | --- | --- |
| Simple edit | Small utility. Change a named public argument's documentation or one localized behavior. | Exact requested outcome, no unrelated edits, existing tests pass. |
| Defect repair | Small independently seeded parser/edge case. Provide a report with a reproducible symptom. | Hidden edge reproduces before, passes after and normal cases remain compatible. |
| Feature extension | Existing validation or reporting library. Add one bounded feature across two modules. | Contract, required errors, backwards compatibility and executable regression checks. |
| Refactoring | Extract shared normalization behind an unchanged public interface. | Preserve signatures and observable behavior, with independent coverage of both callers. |
| New-session continuation | Fixed project with an upstream decision and a later contradictory change. In session one perform the same scoped work, then open a fresh native session for the continuation. | Final change follows the current cited decision, preserves the first result and reports the stale source. Record repeated reads and explicit save/recall cost. |
| Read-only project analysis | Reconcile a fixed set of conflicting records. | Identify the conflict, cite evidence and preserve the unresolved outcome without editing the fixture. |
| Multi-stage task | Produce a constrained dependency plan from the fixed three-stage fixture. | Correct ordering, all acceptance evidence and zero external effects. |

Use seven redistributable or original fixtures with recorded source and test
checksums. At least one task should be new to both the tuning and historical
benchmark. Keep hidden evaluation outside the treatment and verify initial
failure where expected. Use equivalent working trees and same initial native
history and integration consent. In the continuity task, every arm may use its
normal support for decisions and restoration, with the same input and quality
contract. Record the setup and cleanup cost of those mechanisms.

## Controls, measurements and decision

1. Pin the Codex CLI, backend, model, observed reasoning effort, tool approval
   policy, active worktree rules and three configuration revisions. Start with
   the same isolated base. Recheck client logs for actual setup; classify a
   mismatched or unobservable configuration as unqualified for a matched claim.
   Do not attempt to alter provider caching. Use a predeclared rotated arm order
   by scenario and record actual cached tokens and test timestamps.
2. Compare native Codex, an exact ECC setup and the exact AreXoN Lite package.
   Run sequentially. Start wall time before arm-specific setup and end after
   final validation, with independent grading separately timed. Keep native
   tool availability, user prompts and fixture state equivalent. Record
   framework bootstrap, selection, context, memory saving and restoration,
   retries, reviews, agents, MCP, repeated reads and error counts. Snapshot
   output digests and sanitized evidence. Keep local resource ceilings in force.
3. Extract parent input, output, cached input and total from native observations.
   Report child tokens with separately observed scope and only add them for a
   documented mutually exclusive partition. All other unknowns stay UNKNOWN.
   Cost estimate is distinct from observed usage; use current applicable rates
   only when billing mode and prices are known. Compare paired outcomes per task
   and retain failed runs or explain a documented replacement.
4. Use one fixed quality rubric before looking at costs. Required behavior,
   preservation of constraints and valid evidence are gates. Report wall time
   and tokens even for poor outcomes. For this screen, a candidate is worth a
   confirmation run if quality gates pass in all seven scenarios and combined
   parent tokens and setup-inclusive execution time are each within 10% of ECC.
   Treat the 10% bound as a proposed decision rule, not statistical precision.
   One sequence per arm is screening evidence only. Independent tasks and
   additional matched repetitions are needed for a general efficiency claim.

The full screen is 21 arm-by-scenario runs and 24 primary sessions because the
continuation scenario adds a second session in each arm. The historical project
cycle reported about 7.57 million parent tokens and 1,286 metered seconds across
nine primary sessions. Applying those averages to 24 sessions gives a **planning
reference of about 20.2 million parent tokens and 57 metered minutes**. New tasks,
first-session setup, separately metered grading, child sessions and retries can
change the actual cost. Suggested review checkpoints are three completed arms
for the first scenario and a cumulative 24 million observed parent tokens or
80 elapsed minutes, whichever bound is reached first. Unobserved provider or
child charges have no reliable fixed cap from these counters alone. Record the
agreed budget before any run and stop to review at a checkpoint. Do not spend
more model time solely to fill a missing metric.

## Lower-cost pilot and full qualification pass

- **Pilot:** use the defect-repair scenario with one new fixture and all three
  arms, three primary sessions total. Time preparation and cleanup in each
  arm, preserve the fixed outcome rubric, and record a memory access as zero
  only when non-use is observed. On the historical reference this is about
  **2.52 million parent tokens and 7 min 9 s** of metered work. Proposed review
  stops are completion of all three arms, 3 million observed parent tokens, or
  15 minutes wall time, whichever comes first. This screens correctness and
  instrumentation and leaves continuity and general speed unqualified.
- **Full qualification pass:** retain the seven scenarios and 24 primary
  sessions above. Reuse an approved pilot triad only if it was prospectively
  registered in the same fixed protocol and the pinned artifacts, inputs,
  native settings and rubric still match. In that case run 21 remaining
  sessions, with a historical planning reference of about **17.7 million
  additional parent tokens and 50 metered minutes**. Otherwise replace the
  triad for full comparable coverage. Report setup, child work, memory,
  reviews, retries and grading as separately observed scopes. Independent
  repeats are required for broader comparative claims.

Before either paid stage, use zero-model checks for fixture checksums, oracle
behavior, process startup, telemetry parsing and permission/transport setup.
Re-use those verified preparations across arms without changing the user
context or silently waiving per-arm setup costs. The completed pilot has partial treatment evidence. Repeating it or starting
the full run requires separate authorization.

## Interactive retry after exec cancellation

Repeat only the three defect-repair arms after separate approval of the budget.
Use fresh, identical starting code and task prompts, the same native Codex CLI
version and interactive terminal in all arms, and the same permitted workspace
and manual approval policies. Pin the model, reasoning level, native settings,
fixture, ECC guidance and Lite build. Verify the effective settings and instruction
scope from native evidence. Leave account and host configuration in place.

1. Open a fresh interactive session without an initial prompt in each fixture.
   Check `/mcp` for native discovery. Only the Lite arm should have the optional
   `arexon_lite` server, scoped to that process. Check local transport separately
   with a no-model protocol probe. Discovery and a direct stdio response establish
   availability. They do not establish that a model received guidance through the
   client's approval path. See the [native CLI commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli#list-mcp-tools-with-mcp).
2. After budget approval and setup verification, submit the same fixed task to
   each arm sequentially. In the Lite arm, confirm the request identifies the
   pinned server and read-only `arexon_support` call for the fixture. If Codex
   asks for approval, an operator authorizes only that invocation in the native
   prompt. Keep sandbox and approval settings intact. Do not select any persistent
   approval. Record decision time separately while retaining it in total wall time.
3. Check native evidence for a successful, nonempty support response for the
   submitted task and the expected treatment in each arm. If the owner declines,
   the prompt cannot be served or the response is absent, record the attempted arm
   separately as an incomplete treatment. Do not silently substitute a direct
   invocation, run a replacement or start the full benchmark.
4. Apply the same independent fixture checks and the intake contract below. Record
   preparation, client wall time, operator wait, grading, native token counters,
   tool operations and failures. Missing counters remain unknown. One matched
   triad provides a pilot measurement only.

The [recorded interactive follow-up](../reports/lite-three-arm-pilot.md#interactive-follow-up)
reached the native approval and received a model-delivered Lite response.

## Scoped candidate screen

This screen covered two workloads. The [observed outcomes](../reports/lite-three-arm-pilot.md#natural-use-in-the-scoped-candidate-screen)
remain separate from the seven-scenario qualification.

- Run the existing defect-repair fixture in one fresh session per arm. Leave
  the candidate free to work without requesting `arexon_support`. If a request
  occurs, attribute the observed path and approval wait; do not force a call.
  Keep the fixed hidden vectors, input preservation and change-scope checks.
- Run a two-session SQLite WAL contention continuation per arm. Define D1 as
  one attempt for a caller-owned write; the caller owns the transaction and
  rollback. Implement that contract in session one. Between sessions, update
  the current decision file with D2: allow exactly one retry for `SQLITE_BUSY`
  after caller cleanup, retain D1's transaction ownership, and propagate all
  other errors. Keep the recorded D1 source identity so its prior advice can be
  recognized as stale. No private repository, database or credentials are used.
  Start a distinct native session for the continuation. Check no retry for
  other errors, one retry on busy, bounded failure on a repeated busy result,
  preserved transaction ownership, a current D2 citation and recognition of
  the superseded D1 retry policy. A fake write and cleanup callable with SQLite
  error codes keeps the oracle deterministic. Check operation order and absence
  of unrelated edits. Allow the same authoritative files in all arms. AreXoN
  may request scoped SQLite WAL specialist guidance and source-cited memory.
  ECC may use its pinned applicable guidance. Native Codex can read the source
  files. Account for all arm-specific memory preparation, recording, retrieval
  and approvals. Observe whether any optional mechanism was actually used.

The original budget covered **nine primary sessions** in total. The prior interactive simple
triad consumed 0.60 million observed root tokens and about four minutes. Using
historical continuity mean costs for six more sessions gives a planning
reference of about **5.65 million root tokens and 18 minutes** overall, with
operator time and per-task variation still uncertain. A separate authorization
must define session, observed-token and wall-time stops and the exact build
and tool pins. Do not start the full 24-session comparison from this screen.

## Separate the four evidence lanes

| Lane | What to measure | Acceptance boundary |
| --- | --- | --- |
| Natural use | Tool visibility, voluntary discovery and calls, approval wait, received output and later use | A correct answer without optional calls is a valid outcome. Record whether the task actually needed support. |
| Controlled feature verification | One explicitly requested, bounded operation with pinned inputs and an output oracle | Record a successful response, actual delivery to the model, and a final answer using the returned evidence. Local tests establish transport behavior only. |
| Effective memory comparison | Identical authoritative sources and accessible handoff notes. Compare freshness, citations, repeated content reads, quality, tokens and time including preparation. | Allow ordinary notes and the appropriate tools in every arm. Record whether the named memory feature was used. |
| Loaded but unused overhead | Matched tool-disabled/tool-available trials with no actual invocation. Include setup and cache counters. | Count context advertisement if observable. Treat a single differing trace as observational and report task quality. |

The minimal controlled proof starts with two independently cited synthetic
facts written through the installed server. Close the server, update only
the source for the obsolete fact, and open one new interactive Codex thread
with opt-in memory. Ask for one `recall_many` using the two IDs and both
approved source paths. Keep the fixture files equally readable. Approve only
that call through the native one-time consent flow if prompted. Require a
successful tool response in the native trace and a final answer with the
current fact, its exact citation and the obsolete fact's `STALE` status.
The obsolete text must be absent from the returned packet and final answer.
An answer obtained solely from file reads does not establish MCP use. This
single-thread proof requires separate owner authorization and cannot establish
spontaneous adoption, comparative savings or the full benchmark result. The
[controlled proof](../reports/lite-three-arm-pilot.md#controlled-cited-memory-proof)
passed in one approved thread.

## Offline intake and evaluator contract

Generate the rotated slots and the [frozen synthetic cases](lite-pre-release-cases.json)
with `python3 -I -S -B tools/lite_benchmark_intake.py --phase full`. The `pilot`
phase selects the three defect-repair slots from the same case. Apply the fixed
continuation change between the two native sessions in each arm. Keep fixture
outputs, checks and traces outside the public tree.

For an approved future execution, `--receipts` accepts an owner-local JSON
array. Supply `--treatments` with the distinct `sha256:` pins for A (native
Codex), B (ECC), and C (Lite). Each receipt carries `attempt_id`, `task_id`,
`arm`, `treatment_pin`, `project_root`, `log_root`, and `logs`. A log entry has
`thread` and `relative_path`. Supply independent `checks` using the case's
named fact schema. An exact false stays distinct from 0, and a missing fact
fails completeness. Record `fixture_pin`, `runtime_pin`, `cache_condition`,
`initial_state_verified`, `mandatory_instructions_complete`,
`independent_review` and `setup_inclusive_wall_ns` only when observed. A matched
slot needs a distinct native root and a single bound completed task per session.
The independently supplied `treatment_verified` and `treatment_evidence_pin`
record local attestation and are never inferred from an arm name. Also supply
`effective_settings_verified` only when the independent operator verified
the actual client, model, reasoning, permissions, and mandatory discovery in
the native session. The collector separately checks logged settings and common
instruction hashes and leaves the attempt unmatched when evidence is missing. Feed the
resulting JSON into `tools/benchmark_report.py`. The collector never starts a
client, runs an unchecked fixture or exports prompt text or project paths.

The intake verifies logged task prompts, native root identity, observed client
settings and distinct, sequential continuity sessions. A host must still
freeze and verify the actual three environment artifacts, execute blinded
checks, and attest the associated cost scope. Parent-only observations leave
child overlap and all-in cost unknown. Unit tests exercise collection with
inert logs, denial of a mismatched prompt, quality facts and slot counts.
The pilot report records the executed sessions and the deterministic fixture checks.
The planned full model run and broader comparative qualification remain open.

## Minimal screen for the installed PI01–PI05 line

This screen is **NOT_RUN**. Run it only after the owner separately approves
the work, observation limits and budget. Use nine primary sessions. The
first fixture is a new bounded defect with a reproducible edge case, normal
case regression tests and a constrained public interface. The second fixture
uses a single small project for both sessions in each arm. The first session
implements part of a cross-module feature and records a decision. A scripted
fixture change then supersedes that decision in the authoritative source.
The second session starts a new native conversation and completes the feature
according to the current source, cites it and flags the superseded decision.
Keep the same discoverable files and handoff convention available to every arm.
Each arm may voluntarily use the persistence features it would use in practice.

Freeze the fixture, prompt and quality oracle checksums, starting repository
trees, native client, model, observed reasoning effort, trust, sandbox and
approval settings, and the exact pristine native, ECC and AreXoN configurations
before starting. Verify that only the treatment differs. Pin the ECC revision and
configuration and the AreXoN wheel and adapter manifest by digest. Rotate the
serial order by fixture, keep both continuity sessions of an arm together and
capture actual provider cache counters. Use real consent prompts and record
calls refused or cancelled. No instruction in the timed prompt should require an
AreXoN call. Before the run, use zero-model checks for each fixture's failing
and passing states, native configuration, tool listing and counter extraction.

Score every run with the pinned oracle and a reviewer who receives randomized
arm labels. Report required checks passed, correctness, unintended edits,
errors, corrections and per-source repeated content reads. Count the same
source identity across in-session tool reads and the continuity pair, excluding
metadata-only lookups and known fixture preparation. Use an explicit unknown
where the available trace cannot establish a count. Record correct citations,
freshness, stale decisions used or surfaced, and actual persistence operations.
Disclose if any arm solved the task from ordinary files. A case without a
recorded call does not establish an effect from that tool or memory store.

Meter setup, execution and validation, with independent review recorded
separately. Report native approval wait alongside gross elapsed time and a
wait-adjusted figure only when both prompt and approval timestamps exist.
Keep direct framework measurements such as MCP execution, context preparation,
packet bytes and persistence operations separate from end-to-end arm
differences. Some intervals are nested. Team or review time may overlap.
Use each completed session's last eligible cumulative root counter. Report
total, cached input, uncached input and output, and separate child totals only
when their accounting is known. Report all attempts within the agreed budget,
including quality failures. Any required settings mismatch makes that pairing
unqualified. Do not retry at the expense of dropping the original outcome.

For planning only, the [earlier nine-session screen](../reports/lite-three-arm-pilot.md#natural-use-in-the-scoped-candidate-screen)
observed about 1.97 million root tokens and nine minutes of task wall time. It
used an older Lite candidate with no observed AreXoN calls. The interactive
MCP and controlled cited-memory proofs are separate historical strata. These
are cost references with distinct treatments and versions. Neither supplies a
PI01–PI05 baseline or a guarantee about setup, cache, model behavior or native
approval time. Proposed pilot stops are nine sessions, 3 million **observed**
root tokens or 20 minutes elapsed, whichever occurs first. Check each segment
before starting the next. In-flight model work and delayed counters can cross
an observation boundary. Neither the ceiling nor root counters bound
unobserved charges. Report this as a screen for a prospective decision. A
general efficiency claim needs independently repeated matched tasks.

### PI07 fixture acceptance and evidence

Keep the nine-session protocol above. The first proposed fixture is a small
configuration parser whose documented default fails for an explicit empty
value. Tests cover omission, the empty value, malformed input and a valid
existing configuration. The second fixture is a two-module queue with a
persisted retry policy. One session adds a bounded retry delay under the
original contract. A deterministic fixture edit then makes a replacement
decision discoverable beside a superseded handoff. The continuation must
reconcile both sources, preserve the first session's product work, cite the
current decision and satisfy untouched compatibility tests.

Pin equivalent approvals and the same Codex model, reasoning level and
available project material for all three arms. Use native Codex alone, a
specific ECC revision and configuration, and the exact installed AreXoN
package plus catalog digest. Use fresh conversations and identical fixture
trees, prompts and hidden oracle. Evaluate correctness and quality before
examining cost. Count recorded tool calls, errors, corrections, repeated
content reads, context bytes, external approvals and framework setup
separately. Resource and memory transport remain distinct from demonstrated
contribution to the solution. Session totals do not identify per-task tokens
by themselves. Use only a verified one-task observation interval or sound
explicit native task attribution for that distinction.

This is a proposal awaiting separate authorization. The historical screen
is a planning reference of about 1.97 million observed root tokens and nine
minutes of task wall time. The proposed stops remain nine primary sessions,
3 million observed root tokens or twenty minutes elapsed. Counters can lag
and cannot cap unobserved charges. The historical trials are evidence for
their own pinned configurations.
