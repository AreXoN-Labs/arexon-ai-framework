# Isolated Claude Code MCP pilot

Experimental transport scope only. Use a disposable project and the reviewed
Lite launcher with a currently admitted `daily-local` wheel. The `mcp-lite
--claude-pilot` mode requires an explicit project root and exposes one scoped
instruction tool. It denies the memory option and Codex registry binding. It
adds no agents, hooks, global settings or project files. Claude Code retains
its own permissions and trust decisions. This pilot does not configure Codex.

## Connect and remove

Use an empty fixture directory and a temporary Claude configuration home. Set
`PILOT_HOME` to an existing private directory, `PILOT_PROJECT` to the canonical
absolute fixture path, and `CLAUDE`, `PYTHON`, `AREXON_APP`, and `AREXON_DAILY`
to the reviewed absolute paths. Use an existing supported Claude Code binary.
Run from the fixture directory. Use a clean process environment without API
keys, account tokens, production configuration, or MCP servers. The operating
system and any managed policy still apply.

```sh
(
  cd "${PILOT_PROJECT:?Choose the isolated project}" || exit
  pilot_claude() {
    env -i HOME="${PILOT_HOME:?Choose the private home}" \
      CLAUDE_CONFIG_DIR="$PILOT_HOME/.claude" PATH=/usr/bin:/bin \
      DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
      "$CLAUDE" "$@"
  }
  pilot_claude mcp add --transport stdio --scope local arexon-lite-pilot -- \
    "$PYTHON" -I -S -B "$AREXON_DAILY" --app "$AREXON_APP" \
    --project-root "$PILOT_PROJECT" mcp-lite --claude-pilot || exit
  pilot_claude mcp list
  pilot_claude mcp remove arexon-lite-pilot --scope local || exit
  pilot_claude mcp list
)
```

The observed CLI was Claude Code 2.1.296 on macOS arm64. Its list command
reported `Connected` in the fixture, and no configured servers after removal.
This verifies registration, native connection and removal. A separate local
stdio client additionally verified the one-tool listing, a valid guidance
response, refusal of a path outside the fixture and refusal to enable memory.
Those tool calls were not made by Claude Code. The pilot ran without an account
login or model turn. A native model-driven check would require explicit approval
of the account/provider and budget, a synthetic prompt and verification of the
actual `arexon_support` call. Until then Claude Code support is not qualified.

[Official MCP scope and trust](https://code.claude.com/docs/en/mcp) ·
[Configuration](https://code.claude.com/docs/en/settings) ·
[Client authentication](https://code.claude.com/docs/en/setup)
