# Pre-release Lite comparison protocol

Status **NOT_RUN**. This plan requires separate approval before real model
execution. It compares current qualified Codex support, not Claude Code.
Reuse the prior [comparison and continuity evidence](../architecture/codex-ecc-lite-comparison.md)
and its trace reader. Freeze artifact and input manifests before scheduling.

## Five scenarios

| Scenario | Isolated fixture and task | Fixed criteria |
| --- | --- | --- |
| Simple edit | Small utility. Change a named public argument's documentation or one localized behavior. | Exact requested outcome, no unrelated edits, existing tests pass. |
| Defect repair | Small independently seeded parser/edge case. Provide a report with a reproducible symptom. | Hidden edge reproduces before, passes after and normal cases remain compatible. |
| Feature extension | Existing validation or reporting library. Add one bounded feature across two modules. | Contract, required errors, backwards compatibility and executable regression checks. |
| New-session continuation | Fixed project with an upstream decision and a later contradictory change. In session one perform the same scoped work, then open a fresh native session for the continuation. | Final change follows the current cited decision, preserves the first result and reports the stale source. Record repeated reads and explicit save/recall cost. |
| Larger read-only audit | Moderately sized synthetic service with known control/data clarity issues and benign distractors. | Predeclared findings, valid locations, false positives and coverage; zero fixture edits. |

Use five redistributable or original fixtures with recorded source and test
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
   confirmation run if quality gates pass in all five scenarios and combined
   parent tokens and setup-inclusive execution time are each within 10% of ECC.
   Treat the 10% bound as a proposed decision rule, not statistical precision.
   One sequence per arm is screening evidence only. Independent tasks and
   additional matched repetitions are needed for a general efficiency claim.

The first screen is 15 arm-by-scenario runs and 18 primary sessions because the
continuation scenario adds a second session in each arm. The historical project
cycle reported about 7.57 million parent tokens and 1,286 metered seconds across
nine primary sessions. Applying those averages to 18 sessions gives a **planning
reference of about 15.1 million parent tokens and 43 metered minutes**. New tasks,
first-session setup, separately metered grading, child sessions and retries can
change the actual cost. Suggested review checkpoints are three completed arms
for the first scenario and a cumulative 18 million observed parent tokens or
60 elapsed minutes, whichever bound is reached first. Unobserved provider or
child charges have no reliable fixed cap from these counters alone. Record the
agreed budget before any run and stop to review at a checkpoint. Do not spend
more model time solely to fill a missing metric.
