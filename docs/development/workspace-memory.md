# Explicit project memory on disk

`arexon.context.workspace_memory.WorkspaceMemory` composes the existing pure
`ProjectMemory`, C02 same-handle FILE reads and `OwnedChanges`. It persists explicit
source-cited facts across process restarts. It does not collect conversations,
execute source files, add a database schema, contact a model or enable a service.
The840 native resources are unchanged.

The trusted host chooses an existing source root and a **separate existing storage
directory**. A dedicated storage root avoids sharing another component's owned
operation namespace. No directory, global configuration or platform permission is
created/changed merely by opening this API.

```python
from arexon.context.workspace_memory import WorkspaceMemory

memory = WorkspaceMemory.open(
    project, source_root, memory_directory,
    owner="project-memory",
    permission_scope=current_permission_scope_digest,
    source_paths=["src/worker.py", "docs/decisions.md"],
    actor=current_host_actor,
    policy_digest=current_policy_digest,
    config_digest=current_config_digest,
)
memory.remember(
    "error-contract", "The worker returns the documented typed failure result.",
    paths=["src/worker.py", "docs/decisions.md"],
    transformation="explicit-fact-v1", confidence=90,
)
receipt = memory.save()
result = memory.search("worker failure")
```

`project` is an existing validated C01 Project record. Roots are absolute paths.
The digest arguments use `sha256:` plus64 lowercase hexadecimal characters.
The host supplies live roots, actor, policy, configuration and source-path ceiling;
saved JSON never supplies authority. Owner labels are self-declarations, not proof
of a human identity. Current platform controls remain in force.

## In-memory refresh cost

A refresh reads and revalidates the same cited files and lineage as before. It
gets source pins and referenced source IDs from the scoped in-memory records.
Serializing the full snapshot is reserved for reporting and durable publication.

A local synthetic check used 128 explicit facts across two unchanged files on
macOS arm64 with CPython 3.14.11. Each of four alternating runs timed 12 warm
refreshes with a monotonic wall clock. The two baseline medians were 37.66 and
37.71 ms, with 36 full serializations per run. The two changed medians were 1.31
and 1.69 ms, with zero full serializations per run. These figures are for the
fixture. The check made no model requests and recorded no token counts.

## Search and reload cost

Relevant search ranks fact IDs and checks the full cited lineage of all
matches. It copies text and complete provenance only for fresh rows included
in the response. Snapshot restore still checks each fact, source pin, scope
and parent relationship. It applies the aggregate text and checkpoint limits
once before the validated instance becomes visible to the caller.

On macOS arm64 with CPython 3.14.11, four alternating baseline and changed
runs used 128 matching facts, two cited files, 64 stale facts and a two-row
response limit. Each run measured five calls including snapshot load and
12 calls starting from an already decoded generation. Whole-call wall medians
were 268.5 and 271.6 ms at baseline versus 28.6 and 30.3 ms after the changes.
Whole-call CPU medians were 268.3 and 271.4 ms versus 28.6 and 30.3 ms.
For the decoded generation, wall medians were 7.98 and 7.69 ms versus 1.38
and 1.24 ms. Fact body copies fell from 128 to two per call. Each call still
read two cited files and returned two current facts plus all 64 invalidation
IDs. Process peak RSS was about 31–32 MiB across all runs. The measurement
covers the named synthetic fixture. It issued zero model calls. Token and
whole-task effects remain unobserved.

## Public interface

`WorkspaceMemory.open(project, root, state_root, *, owner, permission_scope,
source_paths, actor, policy_digest, config_digest, state_path="memory.json")`
constructs and reads the explicitly selected store. `WorkspaceMemory(...)` without
`.open` constructs the host without loading stored facts; this is also the entry
for explicit recovery when only a previous generation remains.

| Method | Behavior |
| --- | --- |
| `remember(id, text, *, paths, transformation="explicit-fact-v1", confidence=100, parents=None)` | Store exact caller-provided text in memory, with freshly acquired FILE pins. Parent source provenance is retained automatically. Return invalidated descendant IDs. No disk publication yet. |
| `search(query, *, limit=None)` | Recheck current store bytes and cited FILE bytes, invalidate stale facts/descendants, then use existing deterministic lexical retrieval and bounded query cache. Return source observations and `native_token_usage=None`. |
| `refresh()` | Reacquire current cited sources and invalidate changed-source facts. No automatic disk write. |
| `forget(id)` | Remove the current fact and descendants, prune their now-unused source references, and revalidate remaining independent facts; publish with an explicit subsequent `save()`. It can forget a missing-source fact without reading the removed source. Older issued copies and the previous generation are separate. |
| `withdraw(path)` | Explicitly remove a source and its dependent facts. This can operate after restart even when that source is now absent, provided the host explicitly allows the path. |
| `save()` | Publish changed facts as a new checked generation, or return UNCHANGED without another operation when bytes are identical. |
| `restore_previous()` | Explicitly reacquire sources and republish valid previous facts as a new generation. It restores no grants and replays no effects; unchanged logical content can remain UNCHANGED. |
| `statistics()` | Return current entry/source/text/query-cache counts, generation and previous availability after freshness checks. |

Search remains lexical, not semantic model retrieval. Supplied confidence is not a
calibrated probability and the API cannot prove a fact is supported by its sources.
The host must select relevant facts and read the actual instructions where needed.
No token saving or reduced reanalysis claim follows merely from a search hit.

## Freshness and ownership

Sources use stable path-derived IDs and raw SHA-256 digests. Every open/refresh
acquires current bytes under the explicit source ceiling using the existing C02
no-follow, same-opened-handle reader. Changes invalidate linked facts and all
transitive descendants; unrelated source facts survive. Sources no longer cited
by any retained fact are removed from the current logical state, so an empty
memory does not keep reading obsolete source files. Initial open-time invalidation
IDs remain observable on the next search/statistics call. Snapshot pins are first
parsed for consistency only, then independently reacquired before restored facts
can be returned. Merely echoing saved pins is never called a freshness check.

Project, owner, permission scope and source/storage root inode identities are
bound to each envelope. Foreign roots, incompatible stores, copied stores with
different storage identity and changed host bindings are rejected. Imported
metadata cannot widen the source ceiling. Source links/hardlinks, path escapes
and unsupported filesystem access fail under existing contracts.

A source read is an observation at that operation, not a promise that an editor
cannot change it afterwards. Cooperating writers must use the adapter. Existing
POSIX operations do not provide compare-and-swap protection against hostile
same-user writers. A live handle rejects an owner edit or a newer cooperating
generation rather than overwriting it. Checksums prove consistency, not publisher
authentication; a newly opened, valid same-owner store is not a signed artifact.

## Publication, recovery and retention

The store has `memory.json` and at most one explicit `memory.json.previous` file.
Changed publication writes the previous generation first and current generation
last through `OwnedChanges`. Both are reread before success. Each file publication
uses the existing fsync and no-replace/retained-inode mechanism. There is **no
cross-file transaction or qualified power-loss guarantee**. The C06 SQLite
metadata-only contract is unchanged.

An orphan previous generation does not silently become empty or active current
state. Construct the host and explicitly call `restore_previous()`. The previous
generation is revalidated against current host bindings and source permissions;
stale source facts are removed rather than reintroduced.

For explicit forget/withdraw after restart when the affected source is already
absent, construct `WorkspaceMemory(...)` without `.open()`, then call `forget(id)`
or `withdraw(path)` and `save()`. The current host still declares the known path
ceiling. Removing the target fact never bypasses fresh checks for the independent
facts that remain. Normal opening refuses unavailable required source bytes.

Only a fully acknowledged APPLIED operation's redundant journal copies are pruned,
after checking the exact receipt, backup hashes and current/previous bytes under
the existing owned journal lock. The owner marker and lock stay. Unknown or partial
journals, unexpected artifacts and changed backups are retained. SAVED with
`journal_retention="RETAINED_REQUIRES_REVIEW"` means the data publication completed
but cleanup did not; it does not claim rollback or cleanup success. Retained
uncertain work can reach the existing32-operation namespace ceiling and requires
explicit reconciliation. The adapter does not raise that limit or rotate roots
to evade it.

Failed/partial publication raises INCOMPLETE. Inspect the existing owned operation
journal before any retry; the API does not replay uncertain work automatically.
Controlled exception tests demonstrate interrupted per-file publication, not a
native process-kill or power-loss experiment. No previously blocked termination
probe is retried.

Facts remain until explicit replacement, source change, forgetting or withdrawal.
Forgetting the current logical fact does not erase the previous generation,
retained uncertain journals or snapshots/copies already issued. A later successful
publication replaces the previous slot; broader secure deletion is not claimed.

Existing pure-memory limits apply:256 facts/sources by default,262144 total fact
text bytes,32 lexical query-cache entries, up to128 source paths per fact and
65536 bytes per fact. Wrapper input snapshots are bounded to1 MiB, the total cited
source bytes read per operation to16 MiB, and source-path ceiling to256 entries.
Storage filenames use the existing portable ASCII subset. Capacity failures are
reported; facts are not silently evicted to manufacture success.

The actual source FILE/restart tests cover persistent facts, derived invalidation,
exact source pins, scope/owner/root mismatches, owner edits, links, idempotency,
previous/orphan recovery, explicit deleted-source withdrawal, stale cooperating
handles, live/cold missing-source forgetting,35 ordinary saves with bounded completed-journal retention, unknown
artifact preservation and controlled interruption. They do not qualify installed
CLI integration, native-client delivery, model task quality, general erasure,
cross-platform support or power-loss durability.
