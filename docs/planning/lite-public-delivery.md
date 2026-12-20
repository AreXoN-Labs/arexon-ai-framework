# First public Lite delivery checklist

The published BP03 package, accepted local a9 installation and current Lite
development builds are separate channels. The [public status record](../reports/public-status.md)
identifies their evidence. This plan reuses the owned wheel lifecycle and
native project integration. The target is a guided setup that verifies its
runtime and package and connects a trusted project with one explicit action.

## Existing foundations

| Mechanism | Existing observed scope | Required public qualification |
| --- | --- | --- |
| Install and update | A read-only lifecycle preflight checks an exact wheel, available runtime and absent target. It reports the SQLite version floor and Codex presence without changing either. A digest-pinned wheel installs inside a new owned directory. The isolated updater can test startup and switch the selected application while preserving the previous one. | Test an authenticated public download, fresh install and upgrade on each offered platform. |
| Rollback and uninstall | The retained local updater verifies the old receipt before switching back. The lifecycle removes unchanged owned files and preserves modified and unrelated files. | Confirm installer recovery from interruption and previous-version rollback after fresh launch. Verify uninstall preserves separate user files, configuration and memory. |
| Project manager and Codex integration | Local project detection and explicit activation can use trusted project configuration or process-scoped registration. The native CLI retains its permissions. | Exercise native CLI setup, existing-setting preservation, disconnect and clean resume for each advertised client. Keep integration optional. |
| Integrity and provenance | Wheel and runtime admission bind package bytes to the owned installation. Development artifacts record source evidence and the wheel digest. An unsigned manifest can be prepared for an eligible alpha. | Sign the qualified artifacts with an independently chosen trust anchor. Verify publisher identity, source-to-wheel provenance, notices, component digests and unauthorized-package rejection. |
| Python and SQLite | The product requires an admitted CPython from the supported families. BP04 metadata state requires SQLite 3.51.3 or later and the admitted namespace. Hosted test runtimes have their own scope. | Pick a redistributable runtime strategy per platform. Preserve the SQLite floor and verify the actual loaded provider and filesystem backend. |

## Distribution path by platform

| Platform | Proposed delivery | Qualification before offering |
| --- | --- | --- |
| macOS arm64 | Preserve the existing PSF package intake and owned lifecycle. Decide between a signed PKG wrapper and a guided delivery that keeps the vendor package intact. Reuse the versioned launcher and wheel-manifest verification. | Verify vendor runtime and SQLite, package signing/notarization for the chosen path, fresh install, explicit project integration, update, rollback and uninstall. |
| Windows x64 | Use a signed MSI or EXE wrapper around the same versioned lifecycle and verified runtime. Keep application state on an approved local NTFS path. | Installed BP01–BP04 hosted tests passed with explicit NTFS at `d0ab724`. Verify installer privilege scope, runtime load identity, packaging trust and the native client workflow separately. |
| Linux | Use a signed distro-specific package or a verified local installer for a defined distribution and architecture. Prefer a qualified runtime and SQLite provider or an isolated distributable pair. | Verify native library provenance, permissions, upgrade/rollback, local filesystem limits and client integration on each promised distro and architecture. |

The packaging format and publisher identity have separate acceptance.
The decision authorizes neither a system installation nor a signing key.

## Shared preflight and platform wrappers

Use the [development installer preflight](../user-guide/installation.md#development-lite-preflight)
from each future wrapper after the wrapper authenticates its artifacts. Keep
wheel admission and update/rollback in the existing tools. A below-floor SQLite
observation blocks the requested SQLite feature on that runtime. It leaves the
native client and independent support available. Executable discovery is not
project trust, a native connection, or publisher authentication.

The macOS intake already checks an official, notarized PSF installer and can
produce framework-only Installer choices for a later approved operation. A
Windows wrapper should hand a verified, independently scoped NTFS installation
to the same lifecycle. The Linux wrapper needs a qualified distributable runtime
and actual library load verification for its advertised distributions. No new
platform installers, signing credentials or system packages are supplied by
preflight. The [cross-client installation design](../architecture/multi-client-readiness.md)
describes independent enrollment as a future boundary.

## Release gate

- [ ] Select the exact Alpha source revision and checked artifact. Confirm the
      source on main, candidate version and tested wheel digest.
- [ ] Record authorized publisher identity, trust anchor and verification process.
      Retain runtime and dependency notices and any redistribution conditions.
- [ ] Validate Python, SQLite and native loader identity with the offered setup.
      Complete the relevant product, security and integration checks.
- [ ] Exercise fresh install, existing-project enablement and clean native
      startup with unavailable optional support.
- [ ] Exercise update, interrupted switch, rollback and uninstall. Verify
      retained user configuration, project data and separate memory.
- [ ] Reconcile the public README, changelog, capability evidence, installation
      guide and platform limitations against the exact artifact.
- [ ] Obtain independent review and separate owner approval for the official
      pre-release and its tag.

[Published-package lifecycle](../user-guide/installation.md) · [Local Lite guide](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/user/quickstart.md) · [Development and release workflow](../development/workflow.md)
