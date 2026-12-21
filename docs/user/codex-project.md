# Use AreXoN Lite in a local Codex project

The `daily-local` candidate exposes `arexon_support` for text guidance and can
expose `arexon_memory` when memory is explicitly enabled. Codex
continues to discover the project's own `AGENTS.md` and native skills and runs
the task under its existing permissions. Once Codex trusts the project and
loads its configuration, it starts the AreXoN stdio server on demand. The tool
selects required rules and bounded optional guidance locally and returns one
plain-text packet. The current task and affected paths determine the packet.
Memory is an explicit opt-in and uses the existing source-cited project store.

## Connect one project

1. Use the already admitted CPython 3.14.11 interpreter and install the
   exact daily-local wheel in a new owned path from the reviewed checkout. Set
   `AREXON_WHEEL` to the artifact and `AREXON_WHEEL_SHA256` to the
   `sha256:` value for the exact build in the [local qualification report](../reports/sm01-local-qualification.md).
   Use the `daily-local` profile. The accepted installation can stay installed.
   Match the intended wheel by digest because more than one test artifact carries
   the local a9 version label.

   ```sh
   "$AREXON_PYTHON" -I -S -B tools/lifecycle.py install \
     --wheel "$AREXON_WHEEL" --sha256 "$AREXON_WHEEL_SHA256" \
     --target "$AREXON_APP" --payload-profile daily-local
   export AREXON_PYTHON
   ```
2. In your project's local Git exclusions, keep the generated configuration
   and its recovery journal private. Exclude `.codex/config.toml` and the
   `.codex/.arexon-operations/` directory. When enabling memory, also exclude
   `.arexon-session/`. Use `git rev-parse --git-path info/exclude` to locate the
   checkout's private exclusion file. A tracked config or journal needs prior
   owner reconciliation before the installer can update it.
3. Run this from the reviewed Framework checkout. Quote the absolute project
   path, or run with the project as the current directory and omit the root
   flag for automatic discovery of the nearest Git root.

```sh
./arexon --app "$AREXON_APP" --project-root "$PROJECT" project enable
./arexon --project-root "$PROJECT" project status
```

Pass `--memory` on `project enable` if needed. The default exposes only guidance.
In the interactive Codex CLI, open the folder, use its normal trust flow and
start a new local task. Run `/mcp` to confirm `arexon_lite` is connected. The
operator command checks local files and reports client observation separately.
Client versions, workspace policy and trust determine actual availability.

For a first check, ask Codex to use `arexon_support` with a read-only task and
one known source. For work with a changing file scope, request fresh guidance
when the scope changes. Omit optional material by requesting `without_optional`.
Run routine, self-contained tasks natively. Request `arexon_support` when
project-specific rules or specialist context would help. Keep requesting the
registered project guidance for implementation or review in projects that use
an AreXoN guidance catalog. Local selection can
choose LIGHT for a bounded repair, SMART for standard work or a specific
specialist match, and DEEP for broader work. To inspect full instructions and
resource metadata, use the local support receipt and catalog. The Codex MCP
reply retains rule titles, identities and operational sections, with shared
scope stated once. Project instructions retain their native order.

The local endpoint and trusted project configuration are documented by OpenAI
in [MCP configuration](https://learn.chatgpt.com/docs/extend/mcp#connect-codex-to-an-mcp-server)
and [Config basics](https://learn.chatgpt.com/docs/config-file/config-basic).

## Disconnect and recover

```sh
./arexon --app "$AREXON_APP" --project-root "$PROJECT" project disable
./arexon --project-root "$PROJECT" project status
```

Resume the same conversation after disconnecting if the active client retains
its existing MCP connection. Use the thread ID reported by Codex. The command
removes its unchanged block and
preserves other settings. If the installed app is missing or the managed block
has been edited, use the project's `.codex/config.toml` directly. Review and
remove only the AreXoN block between `# AreXoN Lite managed MCP` and
`# End AreXoN Lite managed MCP` and leave any unrelated configuration in place.
For a machine outside Git, treat `.codex/` and `.arexon-session/` as private
local artifacts. An existing journal can contain a previous configuration and
must stay private. Existing facts, state and recovery evidence stay available
for separate owner-managed retention.

The recommended first pilot is an isolated AreXoN Framework documentation task
with a single known file. Adoption in another project starts with its owner's
approval and a task safe to run under the existing project configuration.

To inspect a managed change, copy its returned operation ID and read the private
journal evidence. This compares the recorded before/after digests with the
current file. A partial result can mean a later edit or an operation still
awaiting recovery. Inspect before deciding whether any new change is needed.

```sh
./arexon --app "$AREXON_APP" --project-root "$PROJECT" project evidence --operation-id "$OPERATION"
./arexon --app "$AREXON_APP" --project-root "$PROJECT" support "Describe the selected source" --source README.md --format receipt
./arexon --app "$AREXON_APP" library rights
```

The support receipt verifies the local rendered text and frame digests. Native
delivery and adherence require separate observation. The rights inventory verifies
the admitted original resources and leaves external rights unevaluated.

## One local registry for several projects

Keep the registry in a private directory (mode 0700 on macOS and Linux). Point
all projects at the same admitted daily-local installation. Add a project once
from its existing directory, then explicitly enable it.

```sh
./arexon projects --registry "$REGISTRY" add sample "Sample project" "$PROJECT"
./arexon projects --registry "$REGISTRY" detect "$PROJECT"
./arexon projects --registry "$REGISTRY" --app "$APP" enable sample --confirm
./arexon projects --registry "$REGISTRY" --app "$APP" launch sample
./arexon projects --registry "$REGISTRY" --app "$APP" launch sample --plain
./arexon projects --registry "$REGISTRY" disable sample --confirm
./arexon projects --registry "$REGISTRY" launch sample --plain --resume "$THREAD"
```

### Enroll a new or imported project

The source manager can create an empty directory and enable session-scoped
support with one explicit confirmation. Use `discover` on a directory created
outside the manager. It suggests the nearest Git root or identifies an already
registered, more specific project. A supplied standalone directory is also
valid. Discovery is read-only and does not search the home directory or enroll
unrelated projects.

```sh
./arexon projects --registry "$REGISTRY" discover "$EXISTING_DIRECTORY"
./arexon projects --registry "$REGISTRY" --app "$APP" enroll existing "Imported project" "$DISCOVERED_ROOT" --confirm
./arexon projects --registry "$REGISTRY" --app "$APP" enroll new "New project" "$NEW_DIRECTORY" --create --confirm
./arexon projects --registry "$REGISTRY" --app "$APP" launch new
```

Set `DISCOVERED_ROOT` to the root reported by `discover`. With `--create`, choose an unused directory under an existing ordinary parent.
A failed enrollment may leave that empty directory available for native work.
The registry rejects attempts to change an existing profile through enrollment.
Session enrollment verifies native MCP settings and uses the same admitted
application and 840-resource library across projects. It leaves project
instructions and MCP files alone. Memory stays opt-in. Registered roots are
eligible for passive Dashboard discovery.

The lower-level `add` command still creates an inactive entry. The default `session` mode
adds a native CLI override for the selected process. Consent binds that exact
installation and launcher. Renew it only when these identities change. A session
profile stops authorizing new support calls immediately when disabled. Its
registry operation leaves the project and Codex session files alone. If Codex
requires a restart, `--plain --resume "$THREAD"` reopens the existing thread
without submitting another task. Session-scoped profiles resume with `--plain`. If
Codex cannot confirm its effective MCP registration, inspect it in Codex
before making a clean-resume claim. A full volume can prevent persisting
registry changes. In that case the existing profile has not been revoked and
the operator can use native clean resume. Native mode also requires `--app` when
disabling its owned project configuration. A failed optional setup opens
Codex with native settings and reports why support could not be enabled. The
[native MCP setting](https://learn.chatgpt.com/docs/config-file/config-reference)
keeps the session server optional. For ordinary
`codex` startup from a Git project, use `add ... --mode native`. This uses the
existing managed, Git-ignored project configuration. Codex loads it only after
the user trusts the project through Codex. The registry checks effective native
registration and rolls back a failed first activation. The registry does not
write user-level configuration. See [Codex configuration precedence](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence).

The dashboard is a passive snapshot. The project-management tab can show a
configured operator entry point, where a local host supplies one. Integration
changes go through the terminal manager and explicit confirmation. Project
memory and project telemetry retain separate scopes. A configuration or
registry status is separate from natively observed MCP use. The latest confirmed
use shown within the selected Dashboard date range comes from a successful
native MCP event in a main session. Unobserved timestamps stay UNKNOWN.

## Native project discovery preview

This opt-in preview uses a per-project enrollment command. Installer-wide
automatic enrollment is a [first-release requirement](../planning/lite-public-delivery.md#first-release-onboarding-contract).
It is a separate qualification scope from the verified preview below.

### Installer opt-in development candidate

On macOS, select **automatic Codex integration** in the guided installer.
The Linux ZIP exposes the same choice at setup. An existing installation can
change the choice through its manager or the installed `automatic-codex`
command. The option installs an AreXoN-owned shell launcher for the ordinary
`codex` command and a marked block in the selected zsh or Bash login startup
file. A changed startup file leaves its previous inode in a private
`.arexon-shell-*` recovery directory alongside it. Open a new terminal after enabling it. The launcher forwards the
original arguments to the installed native Codex executable.

In a local folder, use ordinary `codex` or `codex resume --last`. If Codex
asks whether the folder is trusted, decide in Codex. After granting trust in a
running client, open a fresh ordinary session in that folder. Existing
registered profiles, including disabled ones, retain their settings. An
eligible unregistered folder appears in the manager and Dashboard after the
launcher observes native trust and successfully registers the scoped MCP
server. The 840 resources remain available for on-demand selection. New
automatic profiles leave project memory off.

Fresh POSIX installer setups show a prelaunch status in the terminal.
`ACTIVE` means the native configuration admitted the exact owned project
endpoint and that endpoint returned `arexon_support`. This check sends no
model request. The status describes a fresh local prelaunch check. A running
shared-server session can retain its own configuration. Managed requirements,
unsupported transport settings, and tool filters that hide support fail the
check conservatively. An untrusted folder shows `INACTIVE` and explains the ordinary
reopen after a native trust decision. Codex 0.179.0 can open a completely
empty, unmarked folder without a trust prompt. Begin the project normally
for Codex to recognize its project marker. AreXoN leaves the empty folder
and its trust unchanged. If confirmation fails, native Codex still starts.

The status belongs to the opt-in Bash or zsh launcher. It is unavailable
when the user bypasses that launcher or removes the shell opt-in. The existing
launcher from earlier installs retains its earlier status behavior. Windows
automatic launch status remains unqualified.

Custom configuration overrides, remote sessions and explicitly selected
conversation IDs pass directly through to native Codex for enrollment
purposes. A supported project can still use an existing admitted project
configuration in those sessions. A Git checkout with conflicting or indexed
configuration is left alone. Its shared ignore file is never edited. The
optional discovery hook in the next section remains a read-only preview.

Use the manager's clean Codex entry to launch without AreXoN. Disable
automatic integration to remove the managed shell block and stop its stable
MCP endpoints. Standard removal retains profiles and memory. A retained,
inactive scoped MCP entry can be disconnected with the manual procedure
above. Windows automatic enrollment and clean installer journeys remain
unqualified. See the [readiness evidence](../reports/lite-release-readiness.md).

### Explicit enrollment and discovery

The existing Project Launcher remains available. In a development checkout
with an admitted matching daily-local build, a native project profile can
also expose optional support when Codex starts in that trusted project.
The profile uses the same registry, resource catalog and optional project memory.

For a new native profile, use the existing registry and opt in explicitly.
Substitute the retained interpreter, adapter path, local registry, admitted
app and the chosen project directory:

```sh
python -I -S -B tools/daily.py projects --registry "$REGISTRY" add sample "Sample" "$PROJECT" --mode native
python -I -S -B tools/daily.py projects --registry "$REGISTRY" --app "$APP" native-enable sample --confirm
```

Use exactly the existing Codex project trust UI for the directory. Include
`--memory` in the enrollment command only for a project that should expose
explicit cited memory. Codex retains its native approval rules. When optional
support is unavailable, the client can continue natively.

Running `projects --registry "$REGISTRY" --app "$APP" session-start-config`
with the same adapter outputs one optional Codex hook definition. Review the
definition and add the single handler to the user hook configuration without
discarding any existing handlers. Review and approve it through Codex
`/hooks`. A changed command definition needs a fresh review in Codex.

The startup notice names the project and distinguishes a new directory, an
existing unregistered directory and an existing profile. It leaves project
files and the registry untouched. Ignore the notice to skip integration.
The Project Launcher remains an alternative. Existing profiles keep their
current settings. Save the complete `!` line before you open a fresh CLI in
the directory. Codex may only show the notice once.

1. Review the directory before trusting it. In Codex CLI 0.179.0, choose
   **Trust and continue** when Codex offers it for the intended folder.
   A standalone folder without Git can lack a prompt. In the verified
   standalone fixture, trusting the parent did not load the child's MCP entry.
   If you choose to trust that folder, back up your user configuration and
   set an entry for its exact absolute path in `~/.codex/config.toml` (or
   `$CODEX_HOME/config.toml` when set). Preserve the rest of the file. If an
   entry already exists, edit that table instead of adding a duplicate.

   ```toml
   [projects."/absolute/path/to/project"]
   trust_level = "trusted"
   ```

   Open a fresh CLI in that directory with `codex --cd /absolute/path/to/project`.
   `--no-daemon` can start this CLI independently of an existing daemon. This
   is separate from `/hooks`, which reviews the hook definition itself.
   [Supported trust setting](https://learn.chatgpt.com/docs/config-file/config-reference#projects-path-trust-level).
2. In the trusted CLI, enter the whole `!` line from the notice. This is the
   separate choice to enroll AreXoN. If Git applies to the project, prepare the
   required local exclusions first. The command rechecks directory identity and
   leaves memory off. If a previous attempt failed because the server was not
   visible, rerun the same line after trusting the folder. The command checks
   native MCP registration before recording enrollment.
3. Run `/mcp verbose` and look for the `arexon_lite` server and the
   `arexon_support` tool.

On macOS arm64, an operator observed the preceding suggestion in ordinary
Codex CLI 0.179.0. In a separate fixture with native Codex trust, the exact `!`
command from the new notice enrolled the project. `/mcp verbose` in the same
CLI listed `arexon_support`; memory was absent. The fixture used no model
turn. If the running client has not picked up the new server, resume the same
conversation with native `codex resume`. Update the separate hook definition
only when you are ready to review it in `/hooks`.

For a same-filesystem move of an enrolled project, close the affected
sessions, ensure the old path is absent, then explicitly confirm:

```sh
python -I -S -B tools/daily.py projects --registry "$REGISTRY" --app "$APP" native-rebind sample "$MOVED_PROJECT" --confirm
```

The rebinding operation requires the original owned registration and the
same verified directory identity. It reuses the previously enrolled memory
namespace and refreshes source citations when recalled. A different project
or a copy on another volume needs a new profile. No archive or copied
memory is imported by this operation. If native trust is missing after a
move, the registry keeps the old binding and the destination has no scope
authorization; verify trust and retry the same explicit operation.

Use the existing `projects ... disable sample --confirm` command to
remove the owned native server block. Re-enabling memory after a move can
recover the previous identity from a verified disabled-registration receipt in
the existing ownership journal. Retain that journal if you want to restore the
same memory binding. The independent startup notice can also be disabled in `/hooks`. Use native `codex resume` to choose an existing
Codex conversation. Project memory remains available on request if it was
enabled. Native discovery is a development preview. Its persistent physical
identity verification requires the host to expose directory birth time.
No public installer or all-platform qualification is implied.

### Missing, moved and restored directories

Use the existing project command with the same owner-local registry:

```sh
./arexon projects --registry "$AREXON_REGISTRY" status
```

The report distinguishes available paths, missing paths, identity errors
and unavailable observations. An available path is still subject to the
profile's integration and scoped MCP checks. Registry inspection preserves
settings and memory. Refresh a local dashboard to read the current registry.

When discovery recognizes a previously bound directory after a rename, it
suggests rebind. Open the moved folder, verify its exact native trust and
follow the [explicit rebind procedure](#native-project-discovery-preview).
The directory instance and the former owned MCP block must still match.
For a directory returned to its original path, the present directory and
original scope must still agree. An unrelated replacement or copy must pass
its own enrollment.

When a project should no longer appear in the registry, check the selected
ID and former path. Confirm removal only after checking that no session is
using that profile. For an unavailable directory, the following removes the
registry entry only:

```sh
./arexon projects --registry "$AREXON_REGISTRY" forget sample \
  --expected-path "$AREXON_FORMER_PROJECT" --confirm
```

This leaves project files, MCP configuration, memory and Codex history on
their original storage. If you later return to the project, resolve the
prior owned MCP entry using the [disconnect and recovery procedure](#disconnect-and-recover)
before trying a fresh enrollment. Ordinary enrollment refuses to overwrite a
pre-existing managed entry. Keep the profile when you expect its storage to
return. Deleting a retained memory store is a separate owner decision.

### Check an unrecognized Codex approval setting

AreXoN setup emits its own MCP entry or a process-scoped override. It preserves
the user's approval rules and project trust. Codex CLI 0.179.0 ignores a
top-level `[approval]` table containing `level = 0`. The supported settings
are `approval_policy` and `approvals_reviewer`. If Codex reports the ignored
table, back up the user config first. The isolated check recorded the same
policy and sandbox configuration values before and after the edit. Keep
existing supported settings and revalidate the edited file with a fresh Codex
process. A running daemon can retain a previous startup warning.
[Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

## Maintain a short, source-cited local memory

The explicit memory command operates outside the project tree and requires
an existing, owner-only directory outside Git worktrees and synchronized
folders. Repeat the same approved source list when reopening the store.
A facts file is a JSON array of records with `id`, `text` and `sources`;
each source is a relative path from the explicit allowlist.

```sh
./arexon project-memory --app "$APP" --project-root "$PROJECT" \
  --state-dir "$PRIVATE_MEMORY" --source README.md remember "$FACTS"
./arexon project-memory --app "$APP" --project-root "$PROJECT" \
  --state-dir "$PRIVATE_MEMORY" --source README.md search "maintainer workflow"
```

The command stores only supplied facts. It rechecks current source fingerprints
on retrieval and returns source paths for matching facts. This owner operation
does not activate MCP, call a model or import conversation history.


When you resume a task and need to recover a prior decision, an opted-in
`arexon_memory` tool can retrieve the saved fact and recheck its citations.
Routine work can continue natively. Codex may show only a short MCP
description until the tools are discovered. An advertised tool does not
indicate that it has been called or that Codex used its result.

For an MCP `remember` request, keep `sources` as the complete current allowed
file scope for the store. If the installed tool's input schema lists
`fact_sources`, use it for the files supporting that one fact. Each fact citation must be in `sources`.
For example, if the existing store uses `design.md` and `operations.md`,
a new fact supported only by `operations.md` can set
`sources: ["design.md", "operations.md"]` and
`fact_sources: ["operations.md"]`. Older requests that omit `fact_sources`
still cite every supplied source. The read operations accept only the
explicit `sources` scope.


When you already know the ID of an earlier decision, use exact recall instead
of a text search. Recall returns the explicit fact and its citations after
rechecking the source files for its full lineage. A fresh recall reads only
those sources. A missing or changed citation suppresses that fact without
editing stored memory.

```sh
./arexon project-memory --app "$APP" --project-root "$PROJECT" \
  --state-dir "$PRIVATE_MEMORY" --source README.md recall release-policy
```

For several known related decisions, supply up to eight distinct IDs. The
read-only batch checks each shared cited file once and reports each decision
as `CURRENT`, `STALE` or `NOT_FOUND`. Changed and missing sources appear
once in the source issue map and are linked from the affected decision IDs.
The caller still supplies the current approved source list. A batch reading
directly from the saved generation uses a fresh memory handle. If an opted-in
MCP response would exceed its wire limit, use a smaller batch or the owner CLI.

```sh
./arexon project-memory --app "$APP" --project-root "$PROJECT" \
  --state-dir "$PRIVATE_MEMORY" --source README.md recall release-policy launch-scope
```

A changed or missing source invalidates the facts it supports, including derived
facts. Retrieval still returns independent current facts. The command records
invalidated IDs in its response and leaves stored generations alone during
search. Unsafe source paths, aliases and unverified reads retain their existing
denial behavior.

Inspect available memory checkpoints before explicitly restoring one. Use the
exact digest in `previous.digest`, and repeat the same approved source list.
The restore checks that digest and publishes fresh source-validated facts as
the current generation. It restores neither tools, permissions nor prior
external effects.

```sh
./arexon project-memory --app "$APP" --project-root "$PROJECT" \
  --state-dir "$PRIVATE_MEMORY" --source README.md checkpoints
./arexon project-memory --app "$APP" --project-root "$PROJECT" \
  --state-dir "$PRIVATE_MEMORY" --source README.md restore --expected-digest "$PREVIOUS_SHA256"
```

Native Codex remains available throughout. The memory checkpoint has no authority
over conversation recovery or workspace requirements.
