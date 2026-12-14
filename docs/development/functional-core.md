# Local functional core

Use the retained local interpreter and reviewed installed candidate. Existing
platform permissions, mandatory project instructions and SM-01 remain effective.

```sh
./arexon status
./arexon models
./arexon codex "Implement the current project task"
```

The last command starts the ordinary installed Codex CLI with an automatic task
bootstrap. The running model reads a lightweight catalog, chooses guidance, asks
AreXoN to prepare the original pages, and performs the task. This CLI launch is
implemented; the observed automated route uses the existing Codex task API.
Neither route installs hooks, overrides permissions or requires a separate AI API.
Selection tokens remain part of the task cost.

For the current client task, `./arexon auto "TASK"` emits the same bootstrap
without launching a process. `./arexon discover` exposes descriptors, not bodies.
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
