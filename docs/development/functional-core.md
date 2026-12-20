# Local functional core

Use the retained local interpreter and reviewed installed candidate. Existing
platform permissions, mandatory project instructions and SM-01 remain effective.

```sh
./arexon status
./arexon models
./arexon codex "Implement the current project task"
```

AreXoN Lite is the default handoff on the admitted bundle with a packed rule
policy. Codex remains the task executor. Provide known source paths to prepare
the task once before the ordinary Codex client starts.

```sh
./arexon codex --source src/package/parser.py -- "Fix parsing of an empty field"
./arexon codex --source src/package/parser.py --without-optional -- "Correct a typo"
./arexon support --source src/package/parser.py --format text -- "Fix parsing of an empty field"
```

The client gets one path and reads the task and selected original bodies from
a private temporary directory. If its tool truncates the file, read through
the end in smaller parts before working. The launcher owns the file until the
client returns. Without established paths the deferred handoff lets Codex
identify them before selection. Refresh guidance when the task or affected
paths change. The supported options retain all applicable mandatory rules and
their dependencies.

LIGHT includes mandatory guidance. SMART and DEEP consider at most one
existing skill with specific evidence in the task. Native Codex discovery
remains available. Lite favors focused checks and delegates only for a
concrete need. The repository and platform decide when review is required.
No framework job, agent, provider, review, state store or service starts on
the automatic path. The heuristic uses the task and supplied paths.

Use `--minimum DEEP --expanded` to opt into the broader DEEP recommendations
from the previous launcher. Use `--without-optional` for mandatory guidance
only, including when a native or ECC skill already covers the task. An exact
identity gets one delivery. The immutable library reader reuses verified
asset bytes within each startup and revalidates inputs on a new request.
A different task or affected path set needs fresh guidance.

If optional guidance exceeds the transport budget, compact delivery tries
required guidance alone. An `INCOMPLETE` outcome directs the user to explicit
preparation below. Previous retained applications keep their compatible
handoff. There are no additional providers, services or monitoring hooks.

For the current client task, `./arexon auto "TASK"` emits the bounded deferred
bootstrap without launching a process. Trusted transports that support the full
payload can request `auto --inline --source PATH -- "TASK"` explicitly. `./arexon discover` exposes descriptors, not bodies.
The host reads only original MIT project guidance declared in
`guidance/catalog.json`, within the fixed `guidance/` root. This is a small project
catalog, not automatic support for arbitrary external skill libraries.

A decision must include `catalog_digest`, `task_digest` (SHA-256 of exact UTF-8
TASK), `skills`, `agents`, `confidence` and `reason`. HIGH confidence is required;
otherwise refine the decision. Submit it with:

```sh
./arexon prepare "TASK" --selection decision.json --guidance-license MIT
```

Changed tasks, sources, catalog/project identity, unknown choices and incomplete
closures are rejected. Mandatory instructions and transitive skill dependencies
are retained. Agent guidance is distinct from agent execution. Explicit
`--instruction` preparation remains available. Optional state stores metadata;
preparation does not mark the task complete.

## Independent entry points

These operations can be used after, or alongside, an ordinary Codex session.
They do not require ECC, and using them does not configure ECC or Codex.

| Need | Existing entry point | Activation |
| --- | --- | --- |
| Required rules and one scoped skill | `arexon support --source PATH --format text -- TASK` | Explicit, read-only and integrity-checked |
| Inspect the library or verify a resource | `arexon library info --id ID`, `arexon library verify` | Explicit metadata or integrity operation |
| Passive session report | `arexon observe-tree --thread ID --session-log LOG --output RECEIPT` | Read previously written native logs and write an owned receipt |
| Cited project context | `arexon knowledge QUERY`, `arexon map --source PATH` | Explicit on an admitted profile that ships retrieval |
| SQLite-backed project state and recovery | `arexon state inspect --state-dir DIR` and explicit checkpoint/restore | Caller controls the state directory and snapshot |
| Task and workflow coordination or artifact-bound reviews | Existing `arexon.workflows` APIs | Explicit in-process invocation; native Codex handles actual delegation |
| MCP transport | Separate admitted artifact that ships the adapter | An explicit client/server pairing; absent from the Lite startup |

For a workspace that already uses native Codex or ECC, call only the adapter
you need. The support command emits text to the caller. The observer consumes
completed native session logs and creates a new receipt at the explicit path.

```sh
./arexon --project-root "$project" support --source "$file" --without-optional --format text -- "$task"
./arexon --project-root "$project" observe-tree --thread "$thread" --session-log "$log" --output "$receipt"
```

Project/runtime admission is required for `support`. Observation uses the
existing native log boundary. A log from a different project is rejected.
Child data may be unavailable, and the observer does not sum parent and child
token totals.

### Continue an existing project

ProjectMemory retains explicitly supplied facts. Store independent source groups
separately so one changed pin does not discard an unrelated group. Reacquire
each named source from the authorized project once per restore request, and
validate each group against those current pins. A stale record needs a read of
its authoritative source. Source pins establish the freshness of the declared
inputs and leave responsibility for correct claims and complete provenance
with the caller. Permission checks still apply to every new session.

The [dispatch benchmark](../../examples/project-continuity/README.md) includes
a small [text view](../../examples/project-continuity/render_handoff.py) for
an already validated receipt. It exports the fact text, source names and
stale markers. Keep the original receipt for the source identities and
digests. The view handles data without scheduling work or changing the
default Lite handoff. Its measured change is response size.

The installed API also includes bounded project memory, caller-managed checksummed
snapshots and deterministic trusted in-process workflows. Memory pins and review
identities are supplied claims, not permission or truth proofs. Callback resource
limits and cancellation are cooperative. Durable replay, generic provider routing
and external executable extensions are not implemented by these primitives.
Model IDs and reasoning levels come from native descriptors, including future
values; listing is separate from successful invocation.
