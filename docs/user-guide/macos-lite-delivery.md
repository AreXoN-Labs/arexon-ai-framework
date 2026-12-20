# AreXoN Lite guided delivery for macOS arm64

This archive contains a Lite wheel, its complete adapter tree, and the unchanged
CPython 3.14.11 installer from the Python Software Foundation. Use this archive
only after separately authenticating the distribution. A checksum delivered
inside the archive checks consistency. Publisher authentication starts outside
the archive. The current development ZIP is an unsigned rehearsal artifact.

## Install

1. Extract the authenticated archive as a directory. Keep the unpacked files
   together and open **Install AreXoN Lite.command**.
2. If the required system Python is absent, the launcher verifies the vendor
   checksum, signature and Gatekeeper assessment and offers to open Apple
   Installer. Follow the vendor prompts. Select only **Python Framework** in the vendor's Customize screen.
   The vendor's default choices can install optional shell and system
   integration files. Reopen the AreXoN command if macOS
   leaves the Terminal command waiting after the vendor installation. The setup
   checks the installed Python framework and SQLite before creating AreXoN files.
   An incompatible existing framework requires a separate administrator decision.
3. Choose `install`. Open **AreXoN Lite.command** in
   `~/Library/Application Support/AreXoN Lite`. Choose **Enable a Codex project**
   and confirm the exact directory. This uses the existing process-scoped
   project manager. It does not write the global Codex configuration. Codex
   must already be installed to enable the project; the local application can
   be installed before Codex.

The manager can open a registered project, list profiles, create the passive
Performance Dashboard, or run native Codex. Project support remains optional
and requires the user's choice. To retain or search cited facts, use the
optional memory command with 1–24 explicit project-relative source paths and a
project ID from the manager. For example, from a Terminal window:

```sh
LITE="$HOME/Library/Application Support/AreXoN Lite/AreXoN Lite.command"
"$LITE" project list
"$LITE" project launch my-project --plain
"$LITE" memory my-project --source README.md remember /absolute/path/to/explicit-facts.json
"$LITE" memory my-project --source README.md search project
"$LITE" dashboard -- --since 2026-01-01
```

The facts file is the existing AreXoN memory input, a JSON array with objects
containing `id`, `text`, and `sources`. It can contain private information.
Keep it outside any public distribution. The dashboard reads native Codex logs
locally, limits observations, and writes a single private report which the menu
can refresh. Missing measurements remain unknown. Memory and dashboard do not
request model turns. Project memory stays on demand; the package does not
automatically inject the memory file into Codex.

## Update, roll back and uninstall

Authenticate and extract the next archive, then open its installer and choose
`update`. The current application remains selected until the new version is
admitted, its adapter manifest matches, and its CLI starts. An existing Codex
process keeps its configured optional tools. The manager obtains fresh project
consent when a changed version changes the project pin. This is an explicit
confirmation, without editing MCP files. Use the manager's **Roll back** action
to select the preserved previous release while the update receipt still
describes it. A rollback keeps both payloads. Updating from the same
archive then requires removal of its retained candidate using the owned
lifecycle, or a separately verified new archive. Keep incomplete targets and
receipts for inspection. This path expects the same admitted bootstrap across
the upgrade. A changed bootstrap requires separately verified migration.
Return to the ordinary Codex launcher at any time. The manager's
standalone **Open native Codex** action also works during adapter failures.

Finish any work using the installed tooling before choosing **Uninstall owned
applications**. The uninstall uses the wheel lifecycle ownership checks. It
keeps modified or unrelated files, project profiles, configuration, memory,
reports and the manager files under the private state directory. It does not
remove the vendor-installed Python framework or modify other installations.
A partial operation retains its evidence for inspection. Do not retry an
interrupted update by deleting its receipt or directories.

## Authentication and release gate

For a controlled channel without an Apple certificate, verify the entire
archive with a detached signature against a separately distributed,
independently trusted publisher key before extraction or execution. This route
does not provide an Apple notarization ticket or a Gatekeeper publisher identity
for the AreXoN launcher. Do not disable Gatekeeper or strip quarantine. A public
macOS Installer package distributed outside the Mac App Store should use an
owner-approved Developer ID Installer identity and Apple notarization.
Keep the PSF signature independent. Owner release approval, signing and testing
on a clean supported macOS image remain separate from an isolated user-home
rehearsal.

See [Apple's packaging guidance](https://developer.apple.com/documentation/xcode/packaging-mac-software-for-distribution),
[Apple's notarization guidance](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution),
and the [PSF macOS runtime guide](https://docs.python.org/3.14/using/mac.html).
