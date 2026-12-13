# User experience proposal

Design only; command names below describe intended operations, not a runnable CLI
reference or final Stage 05 grammar. CLI is independently useful; a GUI is optional.
Beginner and advanced paths use the same policy/evidence contracts.

| Journey | Proposed interaction and observable outcome |
| --- | --- |
| Install/first use | Inspect artifact/prerequisites, install per user, show version and an offline public/synthetic example; no model key or global hook required |
| Select/init project | Choose explicit root/state location, inspect proposed files/grants, assign opaque ID and show unresolved storage/path observations before apply |
| Inspect/diagnose | Read-only checks with PASS/PARTIAL/FAIL/BLOCKED/NOT_RUN and a reason; no implicit repairs, network contact or global state creation |
| Skills/agents | Search small metadata, inspect source/license/grants/conflicts, choose a minimal bundle/profile; role loading does not spawn agents |
| Prepare task/context | State desired outcome and acceptance, preview source/required instruction coverage, budget and handoff scope |
| Verify/review | Show declared versus observed/evidence-supported/independent outcomes; missing or stale evidence visibly prevents qualified completion |
| Switch/resume | Choose project/task/checkpoint; display identity drift and incompatible/unknown effects; preserve valid work without blind replay |
| Update/remove/rollback | Preview immutable owned changes and data compatibility; retain unrelated files, report rollback scope and require separate data/effect reconciliation |

Errors should include a stable code, affected scope/operation, safe explanation,
what was observed and the next permitted action. Never print secret values or a
raw private source excerpt in a public diagnostic. Unknown prerequisite explains
why a claim/action is blocked; it is not an invitation to disable a safeguard.
Human-readable output and strict versioned JSON expose the same statuses. Pipeline
exit behavior distinguishes successful inspection, incomplete qualification and
actual failure; exact values belong in Stage 05. Default read-only previews avoid
surprising writes; an explicit user-requested reversible operation need not create
repetitive confirmations. Sensitive actions bind approval to exact content/scope.

The future dashboard reads project/task states, usage/cost provenance, checkpoints,
test/gate results and diagnostics through C08/C07 ports. It shares authorization,
redaction and error semantics; model/output text is escaped data. No raw command
or JavaScript execution from displayed content. A GUI is not a second policy engine
or required daemon. Accessibility/usability, authentication and resource access tests
are necessary before any graphical support claim; no visual UI is implemented here.
