# FS-P03-B — approved macOS runtime intake, blocked prerequisites

**BLOCKED.** The owner approved PBS20261211 / CPython3.14.11 / macOSarm64,
one target at a time and1024MiB additional storage. Architecture and execution
authorization do not authenticate the artifact or waive native isolation.
[Execution contract](../planning/bp04-runtime-package-b.md).

Read-only release metadata confirms the pinned asset
`cpython-3.14.11+20261211-aarch64-apple-darwin-install_only_stripped.tar.gz`,
24,114,347bytes, SHA256
`fc033ff8bcac2d58601590d86883d681631f3482132c143672e7fc3179954c47`,
recipe commit `8e4de408f39222dad5101bdc04cf8bab9e8e49b5`, immutable release.
This is availability/integrity metadata, not cryptographic authentication.
[Official release](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211).

| Scope | Actual result |
| --- | --- |
| Existing reference runtime/source/wheel preservation | Six exact protected hashes match prior accepted state |
| Maintained independently admitted verifier | BLOCKED: available local gh/GPG/OpenSSL tools have no independently admitted provenance chain; not executed |
| New trust evidence | Official CLI Linux package-signing documentation is available, but does not authenticate a local macOS verifier or establish an admitted verification host |
| Enforced product isolation | BLOCKED: earlier sandbox-application denial unchanged; no genuine new execution condition and no retry |
| PBS archive download/authentication/extraction | NOT_RUN: B0 unmet; no candidate downloaded |
| Runtime/SQLite/provider/VFS/loader qualification | NOT_RUN: unadmitted artifact cannot execute |
| C09 integration, install/uninstall/update/rollback | NOT_RUN: dependent runtime prerequisites unmet |
| Distribution rights for candidate | PARTIAL/unqualified from existing ledger; no blanket clearance |

The observed CLI2.97.0 release contains a macOS archive and checksum asset; no
separate PGP signature asset was identified in that release inventory. Same-release
hashes, a self-verifying tool and immutable metadata cannot bootstrap its independent
authentication. Official Linux key fingerprints/rotation are a potential distinct
path only on a genuinely admitted host; no host/package installation or alternative
execution was used here. [CLI installation/signing documentation](https://github.com/cli/cli/blob/trunk/docs/install_linux.md).

No old Cosign/Sigstore attempt, sandbox application or denied termination was
repeated. No verifier/runtime binary installed, no system Python/Homebrew change,
no reference-runtime rebuild/replacement, no database/backend change. B remains
authorized but blocked, rather than awaiting another scope approval. A new admitted
verifier/trust chain and genuinely permitted enforced product execution are needed
before dependent work. Do not equate separate BP05 pure-data authoring with this gate.

The11limitation IDs and87capability denominator remain. Read-only evidence,
review and final resource accounting are recorded in the machine receipt;
no entire limitation is closed. Independent review concerns decision/evidence
honesty and preserved boundaries, not artifact/native qualification.
