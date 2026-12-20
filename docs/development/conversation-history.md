# Explicit conversation history

`arexon.context.conversation.ConversationHistory` implements the transcript part
of UCF-025 for a trusted local host. The owner opts in by supplying a C02 Project,
an existing state directory, an owner label and a permission scope. It does not
discover Codex sessions, read ambient logs or capture conversations automatically.
It adds no dependencies, network access, model calls or platform permissions.

```python
history = ConversationHistory(project, existing_state_directory,
                              owner="project-history", permission_scope=scope)
saved = history.append("stable-session-id", explicit_messages,
                       provenance=source_pin,
                       client={"name": "synthetic-client", "version": "1.0"})
# A new host/process reconstructs the same explicitly supplied project/scope.
restored = history.load("stable-session-id", expected_digest=saved["digest"])
history.append("stable-session-id", next_messages, provenance=next_source_pin,
               client={"name": "synthetic-client", "version": "1.0"},
               expected_digest=restored["digest"])
```

Messages use the existing history-compaction fields: `id`, `project_id`, `role`,
`text`, `mandatory`, `active_constraint`, `tool_call_id` and `source_pins`.
Append preserves their exact text, list order and provenance. Existing messages
cannot be replaced or reordered; duplicate message IDs are rejected. Each batch
also retains its caller-supplied source pin (`source_id`, `revision`, `digest`)
and client name/version. Later batches can represent another historical source
revision without claiming that earlier citations are current. Text is preserved
as Unicode, including whitespace; source encodings and full native-client logs
are outside this contract.

The stable session ID selects one SHA-256-derived direct filename. There is no
directory search or path supplied by transcript data. The checksummed strict JSON
snapshot binds session, C02 project identity, owner, scope and storage inode.
Copies cannot be silently adopted by another project, owner, scope or storage
root. Hashes establish consistency, not publisher authentication. The adapter
captures no credentials or live grants automatically; callers must exclude secrets
from explicitly persisted plaintext. Textual permission claims remain historical
data and never restore authority. Imported `SYSTEM`/`DEVELOPER` roles and mandatory flags stay
historical data; they never become current instructions or permissions.

Each snapshot is at most 1 MiB, contains at most 1,000 messages, and limits each
message to 64 KiB of UTF-8 text and 128 source pins. Limits fail explicitly, with
no truncation or eviction. A source pin is a historical caller claim, not proof
that the source supports the text or is currently accessible. A pending, duplicate
or reordered tool sequence is returned as `tool_sequence="INCOMPLETE"`; its
original transcript is retained without executing a tool or restoring a workflow.

## Persistence and failures

Existing `OwnedChanges` anchors no-follow same-handle I/O to the admitted root.
Append requires the exact previous byte digest for an existing session, preserving
concurrent owner edits instead of silently overwriting them. The host must prevent
hostile same-user races. Platform permissions remain unchanged. After acknowledged
publication and reread, the existing reviewed completed-journal retention helper
removes only redundant verified artifacts. Failed or unfamiliar cleanup remains
available for review. There is no automatic deletion of conversation snapshots.

Interrupted or unacknowledged writes return `PARTIAL` with
`UNKNOWN_RECONCILE_REQUIRED`; journal evidence is retained and effects are never
automatically replayed. A readable snapshot proves only available checked
transcript bytes, not that a previous publication was acknowledged. After a
partial result, the host must reconcile the retained journal before requesting
another change; choosing another operation ID does not resolve uncertainty.
This is per-file persistence, with no power-loss or hostile-concurrency claim.

Load always reports `restoration_scope="TRANSCRIPT"`, historical source freshness,
and `grants_restored=false`, `workflow_restored=false`,
`external_effects_restored=false`. It does not restore a native client thread,
task execution state, external effects, instruction delivery or model usage.
Root/client integration and installed C09 qualification remain separate work.

`tests/test_conversation_history.py` covers explicit synthetic cold-host and fresh
process reload, ordering, append provenance, scope isolation, stale writers,
corruption, links, bounds and controlled partial publication. Test preparation is
not execution evidence; actual results must be recorded for the exact artifact.
