# Evidence and verification architecture

C07 owns one assurance model, backed by C06 repositories, C03 source identities and
C02 policy. It separates evidence integrity from truth and independent assessment
(ADRs 009/014/015). All implementation/evaluation behavior remains NOT_RUN.

## Four separate claims

| Claim | Minimum observation | What it does not prove |
| --- | --- | --- |
| Declared complete | Agent/user assertion linked to task/version | That an operation ran or output is correct |
| Execution observed | Trusted runner/observer records action, exact inputs, status and artifacts/effects | Task correctness, scope completeness or independent verification |
| Evidence-supported | Fresh requirement-linked observations and artifact/effect checks satisfy stated criteria | Universal truth, complete host coverage or independent reviewer identity |
| Independently verified | Distinct appropriately scoped verifier/reviewer checks exact artifacts/requirements with recorded method/limits | Human approval if it was AI; every untested client/OS; safety outside observed scope |

Use separate fields, not one ladder that mechanically promotes every receipt.
Task and operation states distinguish planned, started, completed, failed, cancelled
and unknown-effect outcomes. PASS/PARTIAL/FAIL/BLOCKED/NOT_RUN always attach to a
specific check and scope. No owner acceptance silently converts an unexecuted test
into PASS. A digest or signature can authenticate an inaccurate assertion.

## Evidence graph and gates

An evidence record identifies project/task/operation, requirement, source/config/
artifact/client/backend versions, observer, command/method, expected/observed result,
time, status, limitations and artifact digests/locators. Link derived checks and
reviews to their complete input identity set. Drift invalidates affected current
gate eligibility, without rewriting historical observations as if never performed.
A review records distinct author/reviewer identity, type (human/AI/automated), exact
scope and unresolved findings. Changed reviewed content requires renewed scope.

A completion gate queries all mandatory criteria and prerequisite scopes. Missing,
stale, mismatched, failed or blocked mandatory evidence prevents qualified completion.
Positive and negative cases test fabricated intact receipts, wrong revisions,
incomplete instruction delivery, missing artifacts, reused approvals and claimed
external success with no observable effect. A valid JSON schema is only structure.
For research/documents, use source-grounded assertions and independently scored
criteria; uncertain semantic checks stay fallible rather than a universal truth oracle.

The local gate controls only framework-managed status/protected operations. It
cannot prevent an external editor, shell or AI client from declaring success or
performing an unrelated action. Codex handoff/client telemetry does not grant that
control. Surface enforcement coverage explicitly per operation and adapter.

## Journal, review and privacy

Append logical evidence transitions transactionally; retain causal identities and
ownership. Make exports redacted, versioned and interruption-aware, with unknown
or incomplete records explicit. Do not retain raw secrets just to make a journal
immutable. Privacy deletion can remove payloads/derived copies and leave a minimally
sensitive tombstone with restricted hashes where legally/permissibly appropriate;
this invalidates claims requiring removed payloads. A tombstone is not proof that
external copies were erased. No telemetry exporter or public push starts by default.

Mandatory stage reviews remain independent and artifact-bound. A model reviewing
its own output is not independent; a separate AI reviewer still has limitations and
is not a human GitHub approval. CI assertions, structural register tests, source
observations, native runtime tests and comparative benchmarks remain separate scopes.
