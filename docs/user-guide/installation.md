# Install the published BP03 Alpha

Use the [Alpha 3 release](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3)
with the exact tagged checkout. Its Python package version is `0.1.0a3`.
It provides an isolated local CLI, runtime diagnostics and supplied metadata
inspection. For development-only Lite features see the [public verification
record](../reports/public-status.md).

## Verify and install

Use an admitted CPython interpreter from the 3.12.16+, 3.13.18+ or 3.14.11+
branches. The published macOS smoke check used 3.14.11 on arm64. The release
assets list specific CI cells. Each cell has its own evidence.

1. Download your selected archive, `SHA256SUMS`, and `artifact-manifest.json` from
   the same Release. Confirm the archive's SHA-256 against its listed entry in
   `SHA256SUMS`. For example, on macOS run `shasum -a 256 "$ZIP"` with `ZIP`
   pointing to the downloaded archive. Extract only after checking the digest.
2. Check the enclosed wheel against `wheel_sha256` in the archive's
   `bp03-result.json`. These hashes are integrity checks for trusted inputs.
   Use the Release, tagged source, and runtime from sources you trust.
3. From the `v0.1.0-alpha.3` checkout, set `PYTHON` to the absolute path of your
   admitted interpreter, `WHEEL` to the extracted wheel, and `WHEEL_SHA256` to the
   64-character digest without its prefix. Set `AREXON_APP` to a new absolute
   location inside an existing owned directory without symlink or reparse
   ancestors. Run these commands on a POSIX shell.

```sh
"$PYTHON" -I -S -B tools/lifecycle.py install --wheel "$WHEEL" --target "$AREXON_APP" --sha256 "sha256:$WHEEL_SHA256"
"$PYTHON" -I -S -B "$AREXON_APP/arexon_bootstrap.py" --format json doctor runtime
```

The installer validates the wheel and returns an install receipt. Follow its
exact interpreter and bootstrap vector. In PowerShell, invoke the quoted
interpreter with the call operator `&`. Keep machine-specific receipts private.

## Update or uninstall

Install another published version into a fresh target using its own tagged
lifecycle tool. Keep the prior target for rollback and invoke the bootstrap for
the version you intend to use. The Alpha 3 CLI can inspect update metadata
offline. Installation does not resolve dependencies or change global settings.

To remove the selected installation, use its matching checkout.

```sh
"$PYTHON" -I -S -B tools/lifecycle.py uninstall --target "$AREXON_APP"
```

A clean removal reports `REMOVED`. A modified or unrelated file is retained
and can produce `INCOMPLETE`. Preserve the control records while investigating
such a result. For source-build inputs and trusted lifecycle boundaries see
[BP01 technical scope](../development/bp01.md#build-inputs). For CLI examples see
[usage](usage.md).

## Development Lite preflight

From the reviewed source checkout for a retained Lite candidate, use the same
owned path and trusted interpreter you intend to use for installation:

```sh
"$PYTHON" -I -S -B tools/lifecycle.py preflight --payload-profile daily-local \
  --wheel "$WHEEL" --target "$AREXON_APP" --sha256 "sha256:$WHEEL_SHA256"
```

The command checks the exact allowlisted package, fingerprints the interpreter
and checks that the target is absent under an existing ordinary parent. It
reports the loaded SQLite version and whether it meets the metadata-state
version floor. A Codex executable found by native search is only a discovery observation.
Preflight creates no installation or profiles and grants no trust. An explicit
install or update repeats its own validation. Keep the report private if used
with an actual installation. The public release and native integration each
have their own authentication and qualification requirements.

For a fresh owned target prepared by a wrapper, pass `--verify-startup` to
`install`. The installer then runs the admitted bootstrap in a fresh isolated
process and checks its version against the receipt. Successful output contains
the nested install receipt and `startup: VERIFIED`. If this check fails after
installation, the result records `INCOMPLETE` with its owned receipt for review.
The option does not register MCP or start an AI client.
