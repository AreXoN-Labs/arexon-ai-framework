# Local task verification

`arexon.verification.TaskGate` rechecks an observed task against its archived
acceptance baseline and the current exact bytes of every declared subject. It
evaluates the three built-in checks defined in the [CLI specification](../specification/stage-05/cli-specification.md).
The trusted host supplies its attested author identity, the current mandatory
instruction evidence and the read operation. A read returns the current
record revision together with the bytes. Missing observations leave the task
incomplete.

The host can request a scoped review intent after the checks pass. An independent
operator approves the intent through the existing
`TrustedAdmissionHost` connected when the gate is constructed. A fresh ticket
must bind the same observed task revision, subjects,
instruction evidence and configuration. The gate rejects self-review, declared
assurance and serialized receipt data. `ELIGIBLE` describes this one observed
scope. A state adapter still needs authority and a current generation check for
the eventual task transition.

The trusted C08 host can expose `verify evaluate --task ID` through
`VerificationCLIHost`. The host resolves current task data and the live
review ticket. The command accepts only an exact task ID and returns a
scoped outcome. The human-readable output includes the evidence digest
when available. Evaluation performs no state transition. A standalone
client without a verification host reports the command as unsupported.

The operator sees `NOT_RUN` before an observed task revision, `BLOCKED` when
the task or a required subject is unavailable, and `PARTIAL` when completed
checks still need instruction or independent review evidence. An observed
required failure remains `FAIL` when another subject is missing. Incomplete
observations retain the nonzero `INCOMPLETE` exit and cannot authorize completion.

Configuration trust uses the existing admission service and binds the canonical
source digest, content digest and exact capability set. A changed configuration
requires fresh admission. The repository's platform controls and accepted SM-01
macOS scope apply to the caller.

## Procedures

These are original procedures for the operator. Each uses the existing exact
source and result review boundary.

| Procedure | Required inputs | Output and evidence | Stop condition |
| --- | --- | --- | --- |
| Research | A question, scope, source rights and dated sources | Findings linked to source revisions, evidence gaps and independent review of the final findings | A material claim lacks verification or the source cannot be admitted |
| Documentation | Audience, target source revision, supplied scope and expected behavior | Documentation with verified examples, checked references and independent review of the exact output | Evidence conflicts with a stated behavior or a required example cannot be verified |
| Business analysis | Decision, measurement units, dated inputs, assumptions and constraints | Reproducible calculations, assumptions, sensitivity results and independent review of the decision material | A missing input, incompatible unit or unverified assumption can change the conclusion |

## Durable metadata

An explicit `prepare --state-parent` records the task baseline and exact source
and acceptance metadata. Use the `task_id` in its manifest with
`task-state --state-dir STATE --task ID`. Operator transitions additionally need
`--to STATE --expected-revision REV`. They are compare-and-swap updates on the
existing C06 store. The standard launcher holds only operator authority.

A reviewed host can use `TaskLedger.observation_intent` and `TaskLedger.observe`
with an existing live `TrustedAdmissionHost` ticket bound to the task revision,
state namespace and an actual observation digest. The same host can expose
`VerificationCLIHost(..., ledger=ledger)` for `verify record` and `verify complete`.
The first writes historical review metadata. The second requires that exact
record and a fresh independent review in the ledger's actor, config and policy
scope. The host rechecks current subject bytes and the ticket just before the
state write. SQLite checks the current generation, fence and expected revision
inside the transaction. External files can still change after observation, so
historical review records never confer current authority.

Reopening the state namespace preserves the record. A new process must obtain
fresh host admission and reacquire external observations. The stand-alone CLI
has no observer/reviewer integration. Use the exact host interface when your
client can supply those observations and the independent review. The
[isolated owner-attested trial](../reports/sm01-local-qualification.md#isolated-owner-attested-task-trial)
exercises the trusted-host path on a pinned development build.

## Proposed isolated owner and review trial

Use the reviewed `f4cfce839df1f8954ab880334959714d855d05e8` source and admitted
daily-local wheel with SHA-256
`c434d13927da81db1e80f251f047036fa28a6a209ceb30cf23ed2f01c2b7e095`.
Create a new trusted operator workspace and temporary C06 SQLite namespace.
The synthetic result is the exact bytes `42\n`. Pin the acceptance text,
subject bytes, project scope, source revision and cutoff before requesting
approval. The owner approves this one trial and its evidence scope. Record
that explicit decision in the trusted host before creating any ticket.

Assign an independent operator distinct from the artifact author. They check
the original bytes, observed result, current authority and exact scoped review
intent. Use the existing host to record one verified review and request one
eligible completion. Reopen the store to check the retained record. Use a copy
of the fixture for the negative case. Change the subject after attestation,
then expect the stale review to fail before a completion state transition.
Preserve both observations and the exact operation IDs. This trial authorizes
only the isolated database and fixture, with no central configuration,
network publication, model use, or authority escalation. Separate the actual
owner decision from the human review attestation required by the trusted host.
This procedure records neither decision and confers no qualification by itself.
