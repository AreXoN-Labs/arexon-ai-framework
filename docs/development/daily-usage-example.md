# Daily launcher example

`./arexon` runs `tools/daily.py` with retained Python 3.14.11 using `-I -S -B`.
It targets trusted own code on macOS arm64, requires an admitted
candidate and preserves platform permissions. See the
[local quick start](local-mvp-quickstart.md) for prerequisites.

From the repository root:

```sh
./arexon status
./arexon prepare "Review the usage guide" \
  --guidance-license MIT \
  --instruction docs/development/local-mvp-quickstart.md
```

`status` reports the application, runtime and mode.
`prepare` selects explicitly supplied guidance and creates a job directory
containing `context.json`, `request.json`
and `manifest.json`. Repeat `--instruction` for additional exact relative paths.
The manifest supplies a handoff prompt; preparation does not execute it.
`codex` prepares a job, then launches the interactive Codex CLI.

Read original instruction frames in order under mandatory project rules,
perform the authorized task, verify and report actual outcomes.
Tasks remain PLANNED; preparation is not acceptance. State metadata is stored
only with an explicit external `--state-parent`.

`observe` records session-log measurements; unavailable native token
counts remain UNAVAILABLE. Stop on drift or denial. Public distribution,
other platforms and comparative benchmarks remain separate qualification scopes.
