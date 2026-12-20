# Use AreXoN Lite in a local Codex project

The `daily-local` candidate exposes one local `arexon_support` tool. Codex
continues to discover the project's own `AGENTS.md` and native skills and runs
the task under its existing permissions. Once Codex trusts the project and
loads its configuration, it starts the AreXoN stdio server on demand. The tool
selects required rules and bounded optional guidance locally and returns one
plain-text packet. The current task and affected paths determine the packet.
Memory is an explicit opt-in and uses the existing source-cited project store.

## Connect one project

1. Install the exact reviewed candidate with the
   [local installation procedure](quickstart.md). Set `AREXON_APP` to that app.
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
In Codex, open the folder as a local project, use its normal trust flow and start
or reopen a local task. Run `/mcp` to confirm `arexon_lite` is connected. The
operator command checks local files and reports client observation separately.
Client versions, workspace policy and trust determine actual availability.

For a first check, ask Codex to use `arexon_support` with a read-only task and
one known source. For work with a changing file scope, request fresh guidance
when the scope changes. Omit optional material by requesting `without_optional`.
Codex may invoke support from the server instructions when a task matches.
This is task guidance. Mandatory project instructions retain their native order.

The local endpoint and trusted project configuration are documented by OpenAI
in [MCP configuration](https://learn.chatgpt.com/docs/extend/mcp#connect-codex-to-an-mcp-server)
and [Config basics](https://learn.chatgpt.com/docs/config-file/config-basic).

## Disconnect and recover

```sh
./arexon --app "$AREXON_APP" --project-root "$PROJECT" project disable
./arexon --project-root "$PROJECT" project status
```

Open a new local task after disconnecting. Existing client sessions may retain
connections until they close. The command removes its unchanged block and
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
