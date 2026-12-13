# Local project state (BP04)

**0.1.0a4 candidate; PARTIAL. POSIX only, with explicit host admission.**
First install the exact reviewed wheel using [installation](installation.md).
Use a protected local runtime/app and private0700 state parent outside the source
project. Do not use shared/untrusted/network state or grant a model this operator
tool. Windows project state is unavailable. Runtime-only commands still work.
No global ECC/Codex settings, model or network access is needed.

Save one valid Project1.0 request in an admitted local input file. Keep its IDs,
created_at, root_id and origin_instance_id unchanged between preview/apply.
See the synthetic Project example in the Stage05 valid-records fixture. The input
is metadata, never a Permission grant. The tool reads it only through explicit stdin.

```sh
/absolute/qualified/python -I -S tools/project.py \
  --app /absolute/owned/app --root /absolute/source/project \
  --state-dir /absolute/private-parent/new-state --admit-owned-namespace \
  -- --format json init plan --input - < project-request.json
```

This opens no project DB and creates no state. In the output, read the Permission
REQUEST's `scope_digest`; it is a preview, not an approval. Review the intended
source root, target, request and current protected host before applying:

```sh
/absolute/qualified/python -I -S tools/project.py \
  --app /absolute/owned/app --root /absolute/source/project \
  --state-dir /absolute/private-parent/new-state --admit-owned-namespace \
  -- --format json init apply --expected-plan sha256:REVIEWED_PLAN_DIGEST \
  --input - < project-request.json
```

Use64lowercase hex digits after sha256, not the placeholder text. Existing targets,
changed scope or absent safe admission reject. No static TOML is created. For
read-only inspection, use the same host options and unchanged Project request:

```text
-- --format json doctor project --input -
-- --format json status project --input -
```

Project results use OperationEnvelope3.0 with actual state_observation. Exit0 means
the named inspection or operation succeeded, while qualification remains PARTIAL.
Ordinary bootstrap `doctor project` without the operator host is DENIED. Runtime
bootstrap `doctor runtime` remains version2.0 and never touches SQLite/project state.

`task decision` accepts a closed object containing project, decision, exact edges,
expected_generation/expected_revision/fence, operation_id/idempotency_key. It needs
current matching `--expected-plan` and previously stored Task/reference revisions.
It records a historical decision only. Task preparation arrives in BP05; absence of
those prerequisites is explicit INCOMPLETE/CONFLICT, not a simulated task.

Backups/restores are trusted-host APIs in this package, not additional advertised CLI
commands. They support metadata-only stores with no retained object inventory.
Use exact source/destination grants and a new isolated restore namespace; copied
records do not restore permission. Do not remove journals or overwrite state to
turn an INCOMPLETE result into success. After interruption inspect existing effects
before retrying. Failed private targets remain for explicit operator reconciliation.

Uninstall the application using the existing owned installer lifecycle. It does not
remove project state, backup data, user files or global settings. Project data deletion
is separate explicit maintenance; this package makes no forensic erasure promise.
