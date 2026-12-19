# Local functional core

Use the retained local interpreter and reviewed installed candidate. Existing
platform permissions, mandatory project instructions and SM-01 remain effective.

```sh
./arexon status
./arexon models
./arexon codex "Implement the current project task"
```

With a packed rule policy and explicit source paths, the launcher prepares
the task locally before starting the ordinary Codex client.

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

LIGHT includes mandatory guidance. SMART considers one specific existing skill.
DEEP allows up to three skill roots, selective recommendations and native
specialists as needed. The heuristic uses the task and supplied paths.
`--minimum DEEP` raises the level. `--without-optional` suppresses optional
additions. It preserves applicable required controls. An exact identity gets
one delivery. Within a startup, the immutable library reader reuses verified
asset bytes. Each new preparation revalidates the inputs it needs.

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

The installed API also includes bounded project memory, caller-managed checksummed
snapshots and deterministic trusted in-process workflows. Memory pins and review
identities are supplied claims, not permission or truth proofs. Callback resource
limits and cancellation are cooperative. Durable replay, generic provider routing
and external executable extensions are not implemented by these primitives.
Model IDs and reasoning levels come from native descriptors, including future
values; listing is separate from successful invocation.
