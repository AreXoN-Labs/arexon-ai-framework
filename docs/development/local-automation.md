# Project automation for the local macOS candidate

The `automation-local` C09 recipe adds an explicitly started, project-bound MCP
stdio host, persistent cited project facts and observed experiment accounting to
the existing 840-resource product. It requires no ECC installation, model SDK,
additional model API, network service or global Python installation. The accepted
`intelligent-rules` candidate remains a separate frozen benchmark reference.

## Start the reviewed local host

Use the retained, qualified CPython 3.14.11 executable and the reviewed checkout.
`AREXON_PYTHON`, `AREXON_APP`, `AREXON_CHECKOUT` and `AREXON_PROJECT` below stand
for absolute local paths chosen by the operator; they are not shipped settings.

```sh
"$AREXON_PYTHON" -I -S -B "$AREXON_CHECKOUT/tools/daily.py" \
  --app "$AREXON_APP" --project-root "$AREXON_PROJECT" mcp
```

The command is a stdio protocol server, not an interactive shell. A client starts
it with pipes. Stdout carries only protocol messages; failure diagnostics use
stderr. Admission verifies the installed application before importing services.
Use the `automation-local` wheel recipe; an older recipe rejects this service.

Codex officially supports local stdio MCP servers and project-scoped MCP settings
in trusted projects ([official configuration guide](https://learn.chatgpt.com/docs/extend/mcp)).
An operator can add the following table to the existing private project config,
using actual absolute paths and preserving all existing entries:

```toml
[mcp_servers.arexon_project]
command = "/absolute/path/to/qualified/python3.14"
args = ["-I", "-S", "-B", "/absolute/path/to/reviewed/tools/daily.py", "--app", "/absolute/path/to/admitted/app", "--project-root", "/absolute/path/to/trusted/project", "mcp"]
```

This example has not been installed into the owner's Codex configuration. Native
Codex negotiation, discovery and end-to-end task use remain NOT_RUN for this new
transport. Actual installed process-pipe tests establish the pinned
2025-11-25 MCP implementation only; they do not prove compatibility with every
current or future MCP revision. Existing native task handoff remains available.
Do not change benchmark sessions' common configuration during a frozen series.

## What happens during a task

1. `arexon_catalog` returns small, paged domain/resource metadata.
2. The model already executing the task chooses needed resources. Simple work
   can choose no optional skills or agents. `HIGH` confidence must be explicit;
   uncertainty cannot silently be promoted by the adapter.
3. `arexon_prepare` checks the exact task/catalog choice, existing mandatory
   rules, dependencies, conflicts and source pins before importing owned guidance.
4. `arexon_context` returns original frames, at most three per call. Every page
   rechecks current FILE identities. Read all pages; preparation does not prove
   receipt, compliance or completion. Releasing a job frees RAM and retains its
   owned files for explicit retention decisions.
5. `arexon_memory` stores, searches or forgets explicit cited facts under the
   current project/scope. It does not mine conversations or import old grants.
   Source changes invalidate facts and their derived descendants. A cold host can
   explicitly forget a missing-source fact. See [memory and recovery](workspace-memory.md).
   Supply the complete current source ceiling for every retained reference, not
   just the source mentioned by the current query.

Role guidance is not an agent process. This host launches no agents and makes no
model calls. Actual client/agent counters must come from the client observer;
unavailable values remain UNKNOWN. See [observed accounting](benchmark-results.md).

## Ownership and cleanup

The host may create owned `guidance/` imports and private `.arexon-session/`
context/memory state under the selected project. Add `.arexon-session/` to that
project's ignore rules before use; it can contain private project facts. The
Framework repository already excludes it. Existing owner edits, linked paths,
stale pins and unknown operation outcomes are rejected rather than overwritten
or automatically replayed. Imported instructions and recalled facts never grant
filesystem, network or tool permissions.
Private directories enforce the local UID's filesystem permissions; they are not
signed owner authentication. Cancellation or EOF can follow partial callback
effects and does not imply rollback. Unknown effects require explicit inspection.

Close the client to stop the server. Removing its MCP config entry disables
future startup; it does not remove project facts. Preserve state before an
operator-directed cleanup. C09 uninstall removes only verified owned application
payload; project data and the reference runtime remain separate.

[Candidate updates and rollback](candidate-updates.md) ·
[MCP boundaries](mcp-transport.md) · [Native rule setup](native-rules.md)
