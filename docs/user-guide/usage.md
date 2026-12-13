# BP01 CLI usage

Use the exact installed interpreter `-I -S` bootstrap vector returned by the trusted
installer. `arexon` below is its logical name; no global alias is installed.

```text
arexon --help
arexon --version
arexon doctor runtime
arexon status runtime
arexon update inspect
arexon --format json doctor runtime
arexon --format jsonl status runtime
arexon --format json --profile ECO doctor runtime
```

Global options precede the command. Formats: human (default), JSON and JSONL.
Profiles ECO/BALANCED/QUALITY/DEEP AUDIT retain identical mandatory BP01 startup
checks; they do not enable token optimization or later agent execution. Quote the
space in DEEP AUDIT using your shell's normal literal-argument syntax.

`doctor runtime`/`status runtime` report actual CPython version, OS, machine
architecture, isolated/no-site startup and disabled application bytecode writes.
JSON/JSONL is one bounded OperationEnvelope 2.0 plus a scoped emitted AuditEvent;
this is not a persistent audit log or independently authenticated evidence.
Token usage is null: no model/provider is invoked. Runtime inspection PASS qualifies
that runtime observation only; project state requires separate operator admission and native client support remains NOT_RUN.
`update inspect` is offline version inspection; no download or update is performed.

| Result | Exit | Meaning |
| --- | ---: | --- |
| OK | 0 | Requested implemented observation completed |
| INVALID_INPUT | 2 | Invalid/repeated options or arguments; values are not echoed |
| DENIED | 3 | Missing/drifted/unqualified startup or lifecycle scope |
| UNSUPPORTED | 4 | Reserved later-package functionality |
| FAILED | 7 | Runtime/internal/output failure, including a closed output pipe |
| CANCELLED | 130 | Cancellation observed in the managed operation boundary |

Later reader pages, verification, checkpoints/resume, skill validation/activation,
agent execution, token telemetry, config trust, native adapters and update apply
remain UNSUPPORTED. BP03 inert list/show is supported. BP04 project operations
require the reviewed operator host and are DENIED without it; runtime-only commands
never initialize SQLite or launch a native client. An OS/interpreter failure before the bootstrap begins remains
outside the program's result protocol; unsupported nonisolated startup can already
have executed native/site hooks. Always use the qualified vector, not a late denial
as a substitute for safe startup. See [installation](installation.md).


## BP03 supplied metadata

The existing runtime commands retain output2.0. New inert metadata commands use the
existing closed output1.0 (Skill/Agent records), not a widened runtime schema:

```text
arexon --format json skills list --input - < resources/examples/bp03/skills.json
arexon --format json agents list --input - < resources/examples/bp03/agents.json
arexon --format json skills show --id skl-00000000000000000000000000000001 --input - < resources/examples/bp03/skills.json
```

As before, `arexon` is the exact admitted interpreter -I -S bootstrap vector, not a
global alias. Shell redirection supplies user-selected original data; the framework
opens no project/global paths. Only explicit `--input -` is available in BP03.
Lists accept --limit1..1000 and a returned --cursor bound to exact supplied metadata;
show needs --id. Changed inputs invalidate a cursor. Descriptions are untrusted data.
No bundle rights admission, installation, activation, agent launch or native claim
follows from listing. Skills validate/plan-install and agents plan/run remain UNSUPPORTED. BP04
project commands require the reviewed operator host and are DENIED without it. Filesystem discovery/intake APIs require independently
admitted POSIX roots/grants and are unavailable on Windows; stdin inspection is separate.

## BP04 project state

Use the [separately admitted local operator](project-state.md) for init plan/apply,
doctor/status project and task decision. The ordinary bootstrap never infers
project permission from a path or input record. Project observations use version3.0;
runtime observations remain version2.0. State/source operations on Windows remain
unavailable. No model/session/extension execution or token-saving claim.
