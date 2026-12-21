# Durable development artifacts

Accepted development versions use GitHub **Pre-release**, never a stable release or
an implicit PyPI upload. [BP01 0.1.0a1](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.1)
preserves the five original accepted CI payloads beyond Actions' 30-day expiration.
Release assets remain subject to GitHub deletion/account/service availability;
maintainers can retain a separately verified offline copy. No infinite retention or
publisher authentication is promised by a checksum.

## Repeatable acceptance procedure

1. Record owner acceptance of the exact source SHA and version. Verify live PR SHA,
   independent review, required/product CI, rules, comments and publication intake.
   Do not archive an unreviewed mutable checkout as the accepted product.
2. Download artifacts from the exact immutable accepted run using authenticated
   `gh run download RUN --name ARTIFACT --dir NEW_OWNED_DIRECTORY`. Record run, job,
   artifact IDs, OS, architecture, interpreter and source SHA. Hash every file.
3. For each cell, require the original wheel name, version and SHA256 to match its
   `bp01-result.json` or the named package result JSON. Inspect actual wheel payload/RECORD,
   licenses and sanitized reports; a report's digest is not independent provenance.
   Exclude receipts, paths, build logs, CPython, backend/vendors and credentials.
4. Store the unchanged original wheel plus sanitized reports in a per-cell ZIP.
   Put OS/Python in the ZIP name, preserving the wheel's normative filename. Identical
   application bytes do not imply identical ZIP/METADATA/RECORD hashes across hosts.
5. Create `artifact-manifest.json`: format/version, accepted source SHA, CI run/job
   locators, each ZIP and inner wheel name/digest/size, exact test outcomes and limits.
   Include installation, uninstallation, usage, MIT license and known limitations
   from that accepted source, with immutable source links.
6. Produce `SHA256SUMS` for every asset including the manifest, excluding the sum
   file itself. Scan all unpacked content and asset names; obtain independent review
   of the release scope. A checksum proves bytes only, not rights or host trust.
7. Publish the exact accepted commit with an explicit `--target SHA`,
   `--prerelease --latest=false`, a development tag and reviewed `--notes-file` using
   `gh release create`. Do not use current HEAD by default. Check existing tag/source
   before any update; no force tag replacement. Never include a PyPI publication.
8. Re-download each published asset and verify byte-for-byte SHA256 equivalence,
   tag target and `isPrerelease=true`. Save sanitized provenance in the next package
   report. Preserve failed, blocked, skipped and unexecuted scopes.

Future accepted versions repeat this procedure. Publication is an externally
performed maintainer action, not an automatic framework update or grant.
Published BP01–BP03 builds are archived in their explicit Pre-releases.
Development source and installed Lite builds have separate evidence. See
[public status](../reports/public-status.md). An official Release always needs
separate owner approval.

## Development build identity

`0.1.0a9` identifies the retained accepted local app. The next development
base is `0.1.0a10.dev0`. The admitted local builder adds a PEP 440 local label
`+g<12 hex>` when the copied inputs match one Git tree, or `+d<16 hex>` from
their digest when they do not. Retain the build output with the full Git SHA
when available, the source fingerprint and the wheel SHA-256. A missing Git
match is recorded as `null`. The wheel checksum also distinguishes rebuilt
bytes produced from the same source. The local signing-request command rejects
development versions. [PEP 440 version specification](https://packaging.python.org/en/latest/specifications/version-specifiers/)

## macOS arm64 public intake preparation

Keep Python and AreXoN as separately authenticated artifacts. The candidate
uses the runtime delivered directly by the Python Software Foundation for a
future public macOS route. Review the [upstream CPython release](https://www.python.org/downloads/release/python-31411/)
and [publisher signing identity](https://www.python.org/downloads/#macos) independently.
The framework currently ships no bundled Python, Apple libraries or ECC assets.

1. Acquire the official CPython 3.14.11 macOS installer in an owned stable
   download directory. Use `tools/macos_release.py runtime PACKAGE` to verify
   the pinned SHA-256, native Developer ID issuer and notarized Gatekeeper result.
2. In the future delivery workflow install the unchanged verified package in its
   intended system location using the official Apple installer, with owner or
   administrator approval. The extracted framework retains absolute load paths.
   Qualify Python and its SQLite extension in that exact distribution before
   opening product state. The retained local CPython remains the SM-01 runtime.
3. Acquire an AreXoN allowed-signers file and maintainer principal from an
   independently trusted source. The maintainer signs the manifest bytes using
   the installed OpenSSH tool and namespace `arexon-macos-alpha`. The signed
   manifest pins the exact immutable source SHA, target, recipe and wheel digest.
   The following verifier uses that external trust anchor and the closed recipe.

```sh
python3.14 -I -S -B tools/macos_release.py wheel "$WHEEL" \
  --manifest "$MANIFEST" --signature "$SIGNATURE" \
  --allowed-signers "$ALLOWED_SIGNERS" --signer "$SIGNER"
```

The manifest is a JSON object with `schema: arexon-release-1`, `revision` (the
40-hex source commit), `target: macos-arm64`, `wheel` (exact filename),
`sha256` (with the `sha256:` prefix) and `profile: daily-local`. The signed
manifest is an exact artifact authorization. An independently installed trusted
verifier and allowlist are required; do not treat a key delivered beside the
unsigned wheel as an established identity. Keep each verified artifact in an
owned stable directory until install.

Use the existing pinned lifecycle and explicit side-by-side updater after
verification. Check fresh startup, exercise rollback to the retained admitted
application, then use ownership-aware uninstall for the staged copy. The PSF
runtime follows the vendor's lifecycle and license notices and is outside
AreXoN's uninstall plan. The PSF installer and MIT candidate remain separate.
Linux and Windows have separate acceptance scopes. A public release still needs
an owner-approved signing identity, independent artifact review and an actual
runtime/product qualification in the vendor-installed environment.

### Prepare installation choices and an offline signing request

The standard framework can be selected without installing the bundled profile
updater, command-line aliases, applications, documentation, pip or the
free-threaded framework. Verify the installer and ask macOS to preview the
proposed choices before scheduling an installation in the approved environment.

```sh
python3.14 -I -S -B tools/macos_release.py runtime-choices "$PYTHON_PKG" \
  --output "$CHOICES"
installer -showChoicesAfterApplyingChangesXML "$CHOICES" \
  -target / -pkg "$PYTHON_PKG"
python3.14 -I -S -B tools/macos_release.py runtime-installed "$PYTHON_PKG"
```

The last command requires the vendor framework at its normal system location.
It checks the package receipt location and the signed framework, then checks
the actual arm64 Python version and a SQLite in-memory query. Product lifecycle
tests under that exact interpreter remain a separate qualification.

Prepare an unsigned manifest by validating the closed daily-local wheel.
Use the revision from independently reviewed build provenance for that exact
wheel. The request binds the bytes to the supplied revision and does not
verify the source-to-wheel relationship by itself.

```sh
python3.14 -I -S -B tools/macos_release.py signing-request "$WHEEL" \
  --revision "$ACCEPTED_COMMIT" --output "$MANIFEST"
```

The owner selects the release principal and trust anchor before any signing.
The signing station, separate from this utility, signs the reviewed manifest
using its owner-selected identity and the namespace `arexon-macos-alpha`.
For a future AreXoN native installer, Developer ID Installer signing and Apple
notarization are separate from the wheel manifest signature. Keep the vendor
installer intact. See [Apple's notarization procedure](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution).


### Assemble the guided macOS arm64 archive

Build the exact daily-local wheel first. Run the assembler using the trusted
macOS interpreter and the provenance JSON from the existing wheel build.

```sh
"$RETAINED_PYTHON" -I -S -B tools/build_macos_delivery.py \
  --artifact /absolute/path/to/wheel-build.json \
  --output /absolute/path/to/AreXoN-Lite-macOS-arm64.zip
```

The assembler compares launchers, adapters and notices with the pinned Git
revision and reports the version, source revision and archive SHA-256. The
download-first archive retains the exact vendor locator and integrity checks.
Use `--python-package /absolute/path/to/python-3.14.11-macos11.pkg` only for a
private offline rehearsal. That form checks the vendor package in the macOS
trust system and embeds its original bytes.

### Public authentication protocol

The intended release assets are `AreXoN-Lite-macOS-arm64.zip`,
`AreXoN-Lite-macOS-arm64.zip.sha256`, its detached `.sig`,
`install_lite.sh` and its detached `.sig`. The external ZIP manifest has
exactly two lines and a line ending after each:

```text
release RELEASE_TAG
64-lowercase-hex-digits  AreXoN-Lite-macOS-arm64.zip
```

Sign the external ZIP manifest with the owner-approved key using OpenSSH
namespace `arexon-lite-release-v1`. Sign the exact bootstrap bytes under the
separate namespace `arexon-lite-bootstrap-v1`. The independently delivered
`allowed_signers` file maps the `arexon-lite-release` principal to the approved
publisher key. The installer fetches no trust key from the release. Preserve
tag, archive digest and reviewed source as one published unit. Only the owner
can approve key creation, actual signing and release publication.

This path requires no Apple Developer Program account. The separate PSF package
retains its native Apple trust. Gatekeeper remains enabled. A standalone signed
and notarized PKG remains an optional downstream packaging choice.

### Native graphical setup wrapper

Build the native PKG from an exact already-verified download-first ZIP, whose
digest comes from the authenticated release manifest or the closed test receipt.

```sh
"$RETAINED_PYTHON" -I -S -B tools/build_macos_pkg.py \
  --archive /absolute/path/to/AreXoN-Lite-macOS-arm64.zip \
  --sha256 VERIFIED_ZIP_SHA256 \
  --output /absolute/path/to/AreXoN-Lite-macOS-arm64.pkg
```

The Apple Installer wizard targets the current user's home directory and stages
the same files in a versioned directory directly under that home, with no
executable package scripts. Its Finish page gives the path to the staged commands.
The component BOM is checked against that exact leaf and file list. Opening that staged setup is a separate step,
including the existing vendor dependency and project consent flow. The native
wrapper neither selects an active version nor removes existing application data.
A locally assembled unsigned PKG remains an engineering artifact. Verify
Gatekeeper for the exact artifact before opening it. The authenticated ZIP
and Terminal routes remain the public path without an Apple membership.


### Isolated native PKG rehearsal

The same builder can stage an inert rehearsal archive inside a versioned test
folder. Pass a new `--lab-id` chosen for the test. The resulting wizard title
identifies the isolated lab. Its package receipt has a different identifier
from the ordinary setup. It deposits only `REHEARSAL.zip` and `LAB.txt` in a
fresh leaf directly under the home directory. Verify the leaf is absent before
installation. Shared parent directories are outside its BOM.
The package includes no installation scripts and cannot select a live
application, configure Codex or invoke a system dependency installer.
Apple Installer maintains its own normal transaction log and lab receipt.

Before asking the operator to click Install, verify the independently
supplied PKG SHA-256, examine the expanded payload and confirm the exact lab
path and receipt identity. A native trust rejection ends that attempt. On
unmanaged Macs Apple describes a user-authorized, per-item approval when
macOS offers it. It applies only to the independently verified item and is never
automated by Lite. The intended public paths remain the authenticated ZIP
and Terminal bootstrap. See [Apple's app trust guidance](https://support.apple.com/en-us/102445).

After a successful lab wizard, inspect the receipt and ZIP bytes at the lab
path. For the activation rehearsal, extract that ZIP to a fresh scratch
directory. Start the existing `macos_delivery.py` via the retained interpreter
with a new `HOME`, `CODEX_HOME` and `--state-dir` inside that private home.
Use `--rehearsal` for install and a synthetic project only. This exercises the
shared lifecycle without installing Python into the system or copying active
profiles, MCP, launchers, or credentials into the test. The lab test on an
existing OS and the clean-system end-to-end gate remain distinct.


## macOS payload metadata

The unsigned native builder uses the reviewed setup tree to generate a
data-only payload and a matching bill of materials with normalized installer
ownership. The input files and macOS settings are left intact. The candidate
must have no extra AppleDouble entries and pass the publication metadata
check after the final product wrapper is assembled. File bytes, executable
modes, component receipt, current-user domain and the intended architecture
remain part of installer acceptance. This check is independent of signing
and clean-system qualification.

## Publication metadata check

For a PKG from the current builder, the check inspects the bounded gzip/odc component payload
without extracting it and flags AppleDouble metadata entries. These entries
can hold opaque build-host identifiers even when the expected product files
match a verified ZIP. Do not copy their values to reports. Build a distribution
candidate in a clean environment and check it again. Keep Gatekeeper and the
target's security metadata policy active.

Before pushing a candidate, run
`python3 tools/check_delivery_privacy.py --commits "$BASE_COMMIT" "$HEAD_COMMIT"`
with the exact outgoing commit range. Use a public GitHub noreply identity
for both author and committer. The PR security job applies the same check.
For GitHub-created merge commits follow the [pre- and post-merge checks](workflow.md#verify-commit-identities-at-each-protected-merge).
A locally approved public address can be inspected with `--allow-email`;
the hosted check uses the repository defaults.

Run the same tool with `--artifact PATH` for each public ZIP, wheel, PKG
and Windows EXE. Add `--windows-zip PATH` with the EXE's exact embedded
ZIP. Hosted Windows installer candidates must pass the check before CI uploads
them. The hosted Linux and macOS Intel ZIP rehearsals also check their archives.
The check inspects Git identities and recognized commit trailers, ZIP names/comments/extra fields,
selected structured package metadata, Apple Installer metadata, and the
native Windows executable outside its verified embedded ZIP. A finding
identifies the commit role or artifact position without showing matched
data. This check supplements full content, binary payload and history
review. It does not attest package authenticity or scan every possible
encoding or metadata format.
