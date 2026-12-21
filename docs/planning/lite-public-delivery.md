# First public Lite delivery checklist

The published BP03 package, accepted local a9 installation and current Lite
development builds are separate channels. The [public status record](../reports/public-status.md)
identifies their evidence. This plan reuses the owned wheel lifecycle and
native project integration. The target is a guided setup that verifies its
runtime and package and connects a trusted project with one explicit action.


The [guided macOS arm64 archive](../user-guide/macos-lite-delivery.md) reuses the
existing daily-local lifecycle. Its [local rehearsal evidence](../reports/public-status.md#guided-macos-arm64-delivery)
does not close the clean-system, publisher authentication or official release
gates. The download-first recipe keeps the exact PSF package out of AreXoN
redistribution.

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
| macOS arm64 | Guided ZIP and authenticated Terminal paths. Reuse the owned lifecycle and fetch the pinned PSF package directly. Optional Apple-signed PKG can be considered independently. | Test both public artifact routes and first task on a clean macOS guest with the authenticated archive. |
| macOS Intel | Reuse the lifecycle and release trust protocol. Add architecture selection, exact native Python/SQLite verification and x64 client discovery. | Installer and native client qualification on Intel hardware or equivalent eligible x64 environment. NOT_RUN. |
| Windows x64 | Use a signed MSI or EXE wrapper around the same versioned lifecycle and verified runtime. Keep application state on an approved local NTFS path. | Installed BP01–BP04 hosted tests passed with explicit NTFS at `d0ab724`. Verify installer privilege scope, runtime load identity, packaging trust and the native client workflow separately. |
| Linux x64 | Reuse the archive protocol and lifecycle with a distribution-specific adapter and a pinned user-space runtime/SQLite selection. | Verify loader, libc/SQLite, ownership, failure recovery and first client task. NOT_RUN. |
| Linux arm64 | Reuse the Linux adapter structure with its own native artifact manifest and target identifier. | Verify architecture-specific dependencies, isolation and actual client startup before offering. NOT_RUN. |

The packaging format and publisher identity have separate acceptance.
The decision authorizes neither a system installation nor a signing key.

## Shared preflight and platform wrappers

The common contract owns release authenticity, wheel admission, owned install,
atomic selection, rollback, preserved data and uninstall. The system adapter
owns target and tool detection, official dependency acquisition, the privilege
prompt and runtime/filesystem probes. Client setup owns native client discovery,
explicit project consent and configuration scoped to the launched process.
Reuse these boundaries for Windows and Linux after the macOS arm64 gate.
Only the macOS arm64 target is selected by the current bootstrap. Windows and
Linux delivery should consume the same closed wheel manifest and lifecycle,
with platform-specific path ownership, native runtime and dependency checks.
The hosted BP04 results do not qualify a Windows or Linux public installer.

An APP can host a richer wizard but the executable still needs an accepted
identity on the target Mac. A DMG is a carrier and can itself be assessed. It
does not transfer trust to an unsigned inner app or installer. The existing
PKG wizard serves as the optional graphical staging route. The independently
authenticated ZIP and Terminal routes carry the shared installation flow.
See [Apple packaging guidance](https://developer.apple.com/documentation/xcode/packaging-mac-software-for-distribution).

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

### Uninstall across platforms

Every deliverable must install a separate uninstall entry that remains available
after deleting the download. The OS adapter owns entry registration and removal,
graphical prompts where available, and the platform receipt. The shared lifecycle
owns the verified application file scope, progress and result. Preview the
installed version and precise removal scope. Standard removal keeps configuration,
memory and user data. Data deletion requires a second, scope-bound confirmation.
Keep native clients, shared dependencies and unrelated project files. Block only
removal of an installation referenced by a live operation.

Windows needs an installed GUI entry and ownership of its Installer or
Apps & Features registration. Linux needs a locally installed command and preview;
desktop integration is optional where available. Each target requires a real
isolated native test covering standard removal, separately confirmed data removal,
active use, unrelated files, managed MCP settings, receipts and reinstall with
retained memory. The macOS arm64 guided path and native PKG staging receipts
have independent verification requirements.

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

The [readiness evidence](../reports/lite-release-readiness.md) records the current
unsigned development candidates and the exact boundary of their trials. Hosted
Windows and Linux results support the stated lifecycle checks only. The first
release scope must follow the actual clean-system and runtime evidence.

## Clean installation rehearsal and publisher choice

Use a fresh macOS arm64 guest on Apple silicon and create a clean snapshot
before installing dependencies. An existing clean guest minimizes extra disk
use. Otherwise use the free release of [UTM](https://docs.getutm.app/installation/macos/)
with the Apple virtualization backend and an official compatible restore image.
Check eligibility against the [macOS license](https://www.apple.com/legal/sla/).
Ensure the host and guest each satisfy the storage floor after accounting for
the restore image, writable guest disk growth and snapshot space. Keep host
project folders and account credentials outside the guest.

Run the authenticated ZIP route and Terminal route from separate restores.
Use a new guest-local project with a single README and an independently
authenticated candidate. Start separate timers for vendor setup, AreXoN
application installation, Codex project activation and the first task. Start
the task from the manager and request the exact marker in the README. Check
that search paths and credentials remain within the guest. Record the observed
model output, project file digest before and after, runtime origin, SQLite
version, native MCP verification, Gatekeeper behavior and user-visible issues.
Then test update, rollback and uninstall with a config, memory and unrelated
file canary. A signed-in Codex test context is required for the first model
turn. An isolated user-home run on the host is recorded separately.

Exercise preflight, `install --verify-startup`, the exact bootstrap, optional
project registration, candidate update/rollback, and owned uninstall from an
empty user configuration and an absent application target. Check with an
unrelated canary and an optional cited-memory fixture. Verify that rollback
restores the original pointer and retains both versions and memory. Verify
separately that an untrusted artifact or bad digest is rejected before install.
A clean user home on an existing Mac validates only this isolated lifecycle.
Public qualification still needs a clean supported OS image without a preinstalled
AreXoN runtime and the authenticated platform wrapper.

### Graphical arm64 qualification

Use the exact qualification set containing the candidate PKG, its matching ZIP,
the earlier versioned ZIP used as a rollback fixture, operator instructions and
SHA-256 manifests. The product archives contain the setup and uninstall entry
points. Do not use the isolated LAB package as a product or rollback fixture.

Keep the following observations separate from the existing terminal acceptance
and disposable-home dialog rehearsal.

| Step | Evidence to retain |
| --- | --- |
| Product PKG in Finder | Staging completion, matching receipts and payload, and the advertised user-home boundary. |
| Guided setup | Entry opened from Finder, verified native PSF runtime when required, application startup and preserved unrelated files. Record every prompt that still relies on Terminal. |
| Dedicated uninstall after download removal | Finder opens the installed uninstall entry after both downloads and the staged copy are made unavailable. Standard removal keeps configuration and memory. Reinstall reads the same saved fact. |
| Data removal | Second confirmation and preservation on cancellation. Confirmed removal erases only recognized app data. Separately verify removal of owned staging files and receipts when claiming full distribution removal. |
| Update and rollback | Candidate promotion and restoration of the earlier exact wheel, followed by checks of configuration, memory and unrelated files. |

A Finder wizard followed by setup prompts in Terminal does not satisfy the
goal of an entirely graphical flow. A clean guest rehearsal must record which
interactions actually use graphical controls. Installer development for the
remaining platform wrappers follows the arm64 qualification gate with their
own native test environments.

### Publisher and trust options

| Publisher and trust path | Costs and prerequisites | Boundary |
| --- | --- | --- |
| Apple Developer ID Installer under a verified individual or organization | An optional future addition. Apple Developer Program lists USD 99/year, with regional variation. Verify enrollment identity, choose the public publisher name, use the Installer certificate, notarize and validate on a clean macOS system. | Native Gatekeeper/package trust. The upstream Python Software Foundation signature stays separate. [Apple program enrollment](https://developer.apple.com/help/account/membership/program-enrollment/) · [Developer ID](https://developer.apple.com/help/account/certificates/create-developer-id-certificates/) · [Notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution) |
| Windows Public Trust Authenticode using Azure Artifact Signing | Microsoft lists USD 9.99/month for Basic before regional charges. Confirm region and publisher eligibility, official identity validation and a controlled release workflow. A traditional CA-issued code-signing certificate is another option with provider-specific costs. | Sign the Windows wrapper and validate the native trust chain. SmartScreen reputation is an independent result. [Microsoft signing options](https://learn.microsoft.com/windows/apps/package-and-deploy/code-signing-options) · [Azure pricing](https://azure.microsoft.com/en-us/products/artifact-signing/) |
| Detached manifest with an independently distributed OpenSSH public key | Existing verification approach supports an explicit signer and namespace. There is no CA subscription in this design. Budget for secure custody, separate key distribution, revocation and rotation. | Suitable for a controlled channel that already trusts the pinned key. It does not satisfy native Apple or Windows signing. |
| Sigstore OIDC or a signed distribution repository for Linux and manifest provenance | OIDC requires a release identity with an exact issuer/workflow binding, bundle verification and an available trusted verifier. The open-source option does not require the project to buy a signing certificate. Hosted services, CI, distro signing and key custody can carry separate costs. | Portable artifact provenance or distribution-specific repository trust. Neither creates native `.pkg` or `.msi` signatures. [Sigstore signing](https://docs.sigstore.dev/cosign/signing/signing_with_blobs/) · [Sigstore verification](https://docs.sigstore.dev/cosign/verifying/verify/) |

Decide the publisher identity and trust path before creating credentials or
submitting artifacts. For Codex-first macOS distribution, use the detached-signature route. The
optional native Developer ID Installer path remains available if the owner accepts the membership and public
identity. Keep a separate manifest trust decision for non-platform artifacts.
