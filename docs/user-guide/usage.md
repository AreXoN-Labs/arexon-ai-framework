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
that observation only; project state and native client support remain NOT_RUN.
`update inspect` is offline version inspection; no download or update is performed.

| Result | Exit | Meaning |
| --- | ---: | --- |
| OK | 0 | Requested implemented observation completed |
| INVALID_INPUT | 2 | Invalid/repeated options or arguments; values are not echoed |
| DENIED | 3 | Missing/drifted/unqualified startup or lifecycle scope |
| UNSUPPORTED | 4 | Reserved later-package functionality |
| FAILED | 7 | Runtime/internal/output failure, including a closed output pipe |
| CANCELLED | 130 | Cancellation observed in the managed operation boundary |

Later `init`, `read`, `verify`, `checkpoint`, `resume`, `skills`, `agents`, `tokens`,
`config`, `task`, project/adapter diagnostics and update apply return UNSUPPORTED.
No SQLite store, project scan, native client launch or global integration is hidden
behind these names. An OS/interpreter failure before the bootstrap begins remains
outside the program's result protocol; unsupported nonisolated startup can already
have executed native/site hooks. Always use the qualified vector, not a late denial
as a substitute for safe startup. See [installation](installation.md).
