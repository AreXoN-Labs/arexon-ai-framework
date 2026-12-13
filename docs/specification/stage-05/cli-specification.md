# CLI specification

**Specified, not implemented.** `arexon` is the logical command name; BP01's supported
entrypoint is the qualified absolute interpreter/bootstrap vector in
[installation](installation-specification.md). A convenient alias is advertised
only after its wrapper is qualified; ordinary console-script or source `python -m`
startup is not silently accepted as the secure path.

```text
arexon [--format human|json|jsonl] [--profile ECO|BALANCED|QUALITY|"DEEP AUDIT"]
       [--project prj-<32hex>] [--state-dir <explicit-owned-path>]
       <command> <subcommand> [declared arguments]
arexon --version
arexon --help
```

Global options precede the command; unknown/repeated incompatible flags reject.
Pass argument vectors, never shell-evaluate user text. Profile selects optional
work policy, not host permissions/model defaults. Explicit state/root paths request
scope but do not grant it by themselves. Runtime diagnostics/version/help require
no project, SQLite, client, model or global config read. Project modes never create
missing state implicitly. Commands recognized for later phases return UNSUPPORTED
with the prerequisite and no side effects.



| Group | Proposed operations / delivery | Boundary |
| --- | --- | --- |
| init | plan|apply — BP04 | Plan is read-only. apply creates only new owned v1 state/optional absent static TOML; collisions/drift deny |
| doctor | runtime|project|adapter — BP01(runtime),BP04(project),BP05(adapter metadata) | No initialization, migration, repair, install, globals or network |
| status | runtime|project|task — BP01(runtime),BP04/BP05 | No writes; record/project qualification is not promoted by a successful inspection |
| read | snapshot|plan|page — BP05 | Opened bytes/ordered manifest; emission is not native model delivery |
| verify | attach|evaluate|review — BP06 | No raw external command/expression; no imported PASS/identity as authority |
| checkpoint | inspect|create — inspect BP05; create FUTURE | No claim that transcript/file snapshot restores external effects |
| resume | inspect|apply — inspect BP05; apply FUTURE | Unknown acknowledgment or changed grants prevents replay |
| skills | list|show|validate|plan-install — BP03(metadata),BP05(validation); install FUTURE | No automatic install, activation, scripts or whole-library loading |
| agents | list|show|plan|run — BP03(metadata),BP05(plan); run FUTURE | MVP run returns UNSUPPORTED; required review workflow does not imply autonomous agents |
| tokens | show — BP07 | Unavailable is null/UNAVAILABLE, never invented zero or heuristic native usage |
| config | inspect|trust — BP06 | Config cannot mint permissions; no existing TOML/global client rewrite |
| update | inspect|plan|apply — inspect BP01; plan/apply FUTURE | No default network lookup/mutable git fetch; apply UNSUPPORTED in MVP |
| task | prepare|show|claim|decision|handoff — BP05; decision BP04 | Claim is not observed completion; no provider/native client launch or global integration mutation |

## Arguments and effects

`init plan --root PATH --state-dir PATH` is read-only. `init apply` repeats the
exact plan digest and explicitly requests new owned state; existing/foreign/drifted
files reject. Static TOML creation needs an additional explicit absent-file request.
`task prepare --input FILE --criteria FILE` validates the Task, AcceptancePlan and required Sources; `task claim`
records only a claim. `read plan --source ID` produces a digest-bound page manifest;
`read page --instruction ID --ordinal N --expected-plan DIGEST` emits one exact page.
Recording receipts requires explicit state.write, not implicit writes during read.
`verify attach --input FILE` stores untrusted evidence; `verify evaluate --task ID`
uses only admitted built-in checks; `verify review --input FILE` records assurance
and exact reviewed scope, not a self-approved PASS. Source/record lists are bounded
and paginated with revision-bound cursors; raw imported state never authorizes a
transition. `task handoff --adapter codex --output NEWPATH --apply` creates an owned
inert artifact only after plan/privacy/rights admission. It never launches Codex.

`skills/agents list|show` read metadata; validate/plan preserve dependencies, rights
and requested actions. Run/install/activate are unsupported in MVP. `checkpoint
inspect` and `resume inspect` return fitness/unknown effects; create/apply require
future durable/replay qualification. `tokens show` reports source/attempt/epoch
coverage; missing native counters remain unavailable. `config inspect` displays
redacted values/digests; `config trust --expected-digest DIGEST --apply` binds only
the declared config role, never new permissions or global settings. `update inspect`
is offline policy/version inspection; remote check/apply needs later trust-chain
qualification and is UNSUPPORTED initially. These reserved operations are not
additional modules or a claim that the commands exist now.

## Results and exit codes

| Code | Outcome |
| --- | --- |
| 0 | OK: named operation completed in its stated scope |
| 2 | INVALID_INPUT: syntax/schema/type/unknown field |
| 3 | DENIED: no valid action/resource authority |
| 4 | UNSUPPORTED: unavailable contract/version/phase/backend |
| 5 | DRIFT or CONFLICT: changed bytes or revision/generation/fence mismatch |
| 6 | INCOMPLETE: required evidence/coverage/budget prerequisite unresolved |
| 7 | FAILED: observed check/execution/internal failure |
| 8 | UNAVAILABLE: prerequisite module/resource not accessible |
| 130 | CANCELLED: effects and partial state explicitly reported |

JSON emits exactly one bounded OperationEnvelope; JSONL emits one per LF-terminated
frame with stable operation IDs and an explicit terminal outcome. Progress is
bounded redacted stderr, never mixed into machine stdout. No raw exception, complete
argv, secret or private payload is echoed. Error diagnostics provide stable code,
affected scope and a safe next action. Exit0 for `status`/`doctor` qualifies that
inspection only; displayed project statuses may still be PARTIAL/BLOCKED/NOT_RUN.
It never means every task, runtime or integration is qualified.

## Argument typing and bounded lists

Source, task, instruction, extension and agent selectors use their typed record IDs;
no selector evaluates a path or SQL expression. The --input and --criteria FILE operands must be separately
admitted UTF-8 strict JSON matching their named contracts; source --path operands
are original text/binary files with explicit encoding/snapshot handling, never JSON
merely because their placeholder says FILE. Stdin is allowed only with
explicit `--input -` and the same 1 MiB bound. Page ordinal is an unsigned decimal
integer, no sign/exponent/coercion. Digest flags use `sha256:<64 lowercase hex>`.
A mutating `apply`/`trust`/`handoff --apply` repeats `--expected-plan DIGEST`; stale or
missing plan is DRIFT/INVALID_INPUT with no callback. A plan includes the exact
actor/action/project/instance/root/source/config/target identities and proposed
changes; Permission REQUEST scope_digest identifies its canonical scope. The
operator confirms that scope through a trusted channel, not an imported ALLOW.

List operations accept `--limit N` (default 100, range 1..1000) and optional
`--cursor TOKEN` (at most 2048 ASCII bytes). Cursor binds exact query/revision and
must be verified or rejected; it grants no access. Never silently omit a mandatory
instruction/evidence page to fit a list bound. `show` requires one `--id ID`;
`verify evaluate` requires `--task ID`; `verify attach/review` require `--input FILE`.
`task prepare` accepts a Task declaration plus the closed criteria sidecar, not a workflow command string. Root/state
paths are literal arguments; shell/env/template expansion is not part of CLI.
Unsupported combinations return INVALID_INPUT; reserved future operations return
UNSUPPORTED. No default provider, paid retry or client installation is selected.

## First complete source/task/check flow

1. `init plan --root PATH --state-dir PATH`, then `init apply --expected-plan DIGEST`.
2. `read snapshot --path FILE`, then the same command with `--apply --expected-plan
   DIGEST`. It returns an observed Source ID; no preseed/raw SQL or content retention.
3. `task prepare --input TASK.json --criteria CRITERIA.json` previews both closed
   inputs. Its explicit `--apply --expected-plan DIGEST` validates current source
   scope and creates the Task plus owned acceptance Artifact and version-bound edges
   atomically. Task.acceptance_artifact_id binds the actual stored criterion bytes;
   preview's proposed ID cannot select an unrelated existing artifact.
4. `read plan --source ID` previews the full Instruction/manifest. Explicit
   `--apply --expected-plan DIGEST` stores them. `read page --instruction ID
   --ordinal N --expected-plan DIGEST` emits the exact page without implicit receipt.
5. `verify evaluate --task ID` runs only the named built-ins below over currently
   admitted handles. Explicit observation storage needs state.write; unknown check
   IDs/kinds, missing sources/artifacts/operands or stale revisions block the gate.
6. `verify review --input FILE` attaches actual scoped independent-operator assurance;
   `verify evaluate --task ID` can qualify completion only after all mandatory checks,
   instruction coverage and admitted distinct review are current. Imported PASS or
   a task claim never supplies that observation. No model invocation is necessary.

The closed [AcceptancePlan sidecar](schemas/acceptance-plan.schema.json) binds task
ID/revision, source-set digest and exact check IDs matching Task.acceptance_ids.
It is an owned Artifact, not an executable script or a new engine. Initial built-ins:
SOURCE_DIGEST_EQUALS (same opened Source bytes vs expected_digest),
ARTIFACT_SHA256_EQUALS (actual owned Artifact bytes vs expected_digest), and
UTF8_LITERAL_PRESENT (literal Unicode code-point substring, no regex/template/expression,
on the exact admitted UTF8 Source). Each criterion binds subject ID/revision, required=true
and exactly its permitted digest or literal operand. Null/wrong operands, unknown
kinds, duplicate/missing IDs, wrong project/revision or source-set drift reject.

C07 records actual independently admitted execution evidence; ordinary externally
provided TestResult numbers remain claims. Built-in success is not a full-task
quality judgment: every original mandatory acceptance, full instruction requirement
and actual independent review must also be satisfied. The first pack uses these
narrow deterministic checks and distinct review, not a general-purpose command
executor. T06-E2E-01 includes this entire empty-store→file→Source→Task→pages→checks→review
path and negative changed/missing/forged scope. Its product execution is NOT_RUN.

The source-set digest is SHA256 of canonical JSON for the list of {record_id, revision, digest} of every Task.source_id, sorted by source ID. It is rechecked against actual admitted sources before checks or gate qualification; sidecar shape alone does not prove execution.

AcceptancePlan.task_revision binds Task.acceptance_baseline_revision, not the latest
lifecycle revision. C06 retains that immutable Task row and its version-bound source/
criteria edges. C05 may append claim/STARTED/OBSERVED revisions with unchanged
baseline/semantic fields; C07 evaluates against the original baseline and current
source freshness, then performs an authorized VERIFIED CAS. No need to rewrite an
identical criterion sidecar for status changes. All fields except state/revision/
created_at must match the archived baseline; names/criteria/sources/profile/owner/
prerequisites/criterion-artifact changes require a newly proposed baseline at the new
revision, fresh criteria/source edges and revalidation/review. Old review evidence
cannot qualify a changed baseline. Missing baseline is INCOMPLETE; source digest or
criterion semantics drift prevents VERIFIED. Schema-valid status changes in a finite
fixture do not authenticate the actor or prove actual checks/review were performed.
