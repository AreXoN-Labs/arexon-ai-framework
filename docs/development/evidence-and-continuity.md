# Evidence and continuity

## Evidence records

For each claim, record the requirement, observed result, UTC timestamp, repository
revision, command or source, evidence locator and limitations. Prefer CI run/job
URLs and immutable SHAs over screenshots or prose assertions. Keep configuration
evidence distinct from execution evidence, and expected failures distinct from
regressions. A check at one revision cannot silently qualify a changed revision.

| Status | Meaning |
| --- | --- |
| PASS | The stated scope was checked and met its criterion |
| PARTIAL | Some scope passed but coverage or evidence is incomplete |
| FAIL | The checked acceptance criterion was not met |
| BLOCKED | A named prerequisite prevents the check or acceptance |
| NOT_RUN | The check was not executed; explain why |

Keep sanitized reports in `docs/reports/`. Use `docs/reports/stage-00-checkpoint.md`
as the foundation checkpoint rather than inventing a second memory system.
Machine-specific working evidence belongs in ignored `.local/`, if needed, and
must be excluded from Git. Never put secrets into either public or private reports.

## Checkpoint contents

Before interruption, compaction or handoff, record:

- Project, current stage, authorized scope and acceptance/merge gate.
- UTC time, local branch/SHA, remote main/head SHA and observation time.
- Dirty files and changes owned by others.
- Completed work, remaining work and exact next action.
- Commands/results, CI links, review scope, findings and unresolved blockers.
- Own active processes, side effects, rollback and known limitations.

A checkpoint cannot contain its own final commit SHA without changing that SHA.
Use the last observed revision plus the PR's live head or a subsequent external
snapshot. State this reference rule instead of claiming a self-referential SHA.

## Resume and context management

On resume, reload applicable instructions, the owner's latest decisions and the
checkpoint. Compare live Git, open PRs and CI with the recorded state. Retain
valid evidence; repeat checks only where changes or uncertainty justify it.
Continue from the first missing prerequisite, not from an invented fresh start.

Read complete applicable instructions and only relevant supporting material.
Use targeted searches, bounded reads, small diffs and concise summaries with
source locators. If output is truncated, reread the missing content. Do not replace
required rule text or test evidence with a hash or an unsupported summary.
Distinguish source integrity, complete delivery and demonstrated compliance.
Unknown session-level instruction-discovery overrides must remain an explicit
qualification limit; configuration-file inspection alone cannot attest them.

Avoid repeated whole-repository dumps and parallel heavy jobs. Delegate a focused
independent review when required, preserving author/reviewer independence.
Token optimization must not omit mandatory evidence or checks. Report token usage
only when measured. After two failed attempts at the same approach, diagnose and
record new evidence before trying it a third time. Continue independent safe work
when a local prerequisite is blocked.
