# BP04 candidate installation (0.1.0a4)

BP04 retains the pure-Python wheel/runtime CLI and adds explicitly admitted POSIX
project metadata state. It does not install client integrations. Nothing is installed globally. The Python
package version is PEP 440 `0.1.0a4` (the SemVer prerelease equivalent is
`0.1.0-alpha.4`); this is not a stable release or a PyPI publication.

## Prerequisites and trust

Use an externally admitted CPython interpreter: 3.12.16+, 3.13.18+ or 3.14.11+
within those branches. Recommended candidate: 3.14.11. Python 3.15 is not supported
by this first package. The operator must trust the interpreter, native loader,
reviewed checkout and exact wheel; keep runtime/app files unchanged during execution.
The manifest is an integrity observation, not publisher authentication or protection
against a compromised same-user process/OS. See [BP01 technical scope](../development/bp01.md).
SQLite and model/client SDKs are unnecessary for BP01.

Download the wheel from the exact successful PR Actions artifact, or build it from
the reviewed source. Actions artifacts expire after 30 days; no release tag is
created automatically. Verify the SHA256 in that artifact's `bp01-result.json` and
the exact source/CI revision before use. The initial trusted installation deliberately
uses the absolute interpreter/bootstrap vector, without a console-script alias,
activation, `.pth` startup, editable install, resolver or ordinary `python -m arexon`.

## Build and install from a reviewed checkout

In the commands below, `python` means the **absolute path of your admitted interpreter**;
`WHEEL` and `TARGET` are placeholders. Run from the reviewed repository root.
First create an empty local working parent (`mkdir .local`; PowerShell:
`New-Item -ItemType Directory .local`). Existing user/environment files are retained.

Acquire the build-only [setuptools 84.2.1 wheel](https://pypi.org/project/setuptools/84.2.1/#files),
SHA256 `ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2`.
Use an isolated build environment and the [recorded intake limits](../development/bp01.md#build-inputs).
No backend or runtime package is installed globally.

```text
python -I -S tools/build.py --backend-wheel /absolute/setuptools-84.2.1-py3-none-any.whl --work-dir .local/build-bp01
python -I -S tools/lifecycle.py install --wheel WHEEL --target TARGET --sha256 sha256:HASH_FROM_BUILD
python -I -S /absolute/TARGET/arexon_bootstrap.py --format json doctor runtime
```

The builder returns the actual wheel path, SHA256 and size. TARGET must be absent,
under an existing owned parent, with no symlink/reparse ancestors. The installer
validates the pure-wheel allowlist, METADATA/LICENSE/RECORD and pinned artifact,
writes only the new target, and returns a versioned InstallReceipt with the exact
qualified entrypoint. Repeat that vector literally. Relative placeholder paths in
this guide do not authorize any other filesystem scope.

These argument vectors work on Windows too: use the admitted `python.exe` and
absolute Windows paths; in PowerShell invoke a quoted executable with `&`.
Do not use a shell to evaluate data from a receipt. Do not copy raw machine-specific
receipts/admission files into public Git. They contain local installation paths.

## Uninstall and failure handling

```text
python -I -S tools/lifecycle.py uninstall --target TARGET
```

Only unchanged owned files and their known directories are removed. A clean result
is `REMOVED`/exit 0. Modified files, links and unrelated files or empty directories
are retained with `INCOMPLETE`/exit 6; control records remain for inspection/retry.
Malformed scope/receipt/admission is denied before deletion. An interrupted or failed
installation preserves the newly created target and, when possible, a failure marker.
No recursive automatic cleanup, unrelated-file deletion or global uninstall occurs.
A full/unwritable volume can prevent even the failure marker; preserve the target
for manual inspection. Replacing/repairing a drifted installation is not an implicit
update operation. No model invocation, credential access, hooks or background service.


The accepted previous BP01 0.1.0a1 has a permanent [Pre-release](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.1).
Use its own accepted source checkout and instructions, rather than the current
0.1.0a4 installer (exact versions and payloads intentionally differ). Do not combine
an older wheel with a newer lifecycle tool. BP04 candidate archives remain in its
PR CI until owner acceptance; no global installation or PyPI release occurs.

BP02 and BP03 are also preserved in their accepted
[alpha2](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.2)
and [alpha3](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3)
Pre-releases. Use each exact accepted source/install tool for its wheel.
Project commands additionally require an explicitly admitted SQLite build >=3.51.3
and protected local POSIX state namespace; see [project state](project-state.md).
SQLite is optional for runtime-only commands; missing/unsupported project prerequisites
remain explicit. Application uninstall preserves separate project state and backups.
