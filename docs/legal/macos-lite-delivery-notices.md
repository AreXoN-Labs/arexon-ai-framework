# macOS arm64 Lite delivery notices

## Files redistributed in the default ZIP

The application wheel, client adapters, command launchers and documentation are
AreXoN project material. The [MIT license](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/main/LICENSE) applies. The ZIP
retains a root LICENSE, an adapter LICENSE and the wheel's license metadata.
The source catalog identifies all 840 guidance resources as original MIT
material. The daily-local wheel declares no Python package dependencies. The
build tool and historical third-party research material are outside the payload.

Codex and the macOS utilities used by the installer are separate products.
The ZIP contains no Codex binary, client credentials, Apple operating system
files, or third-party Python distributions. Optional setup obtains the original
Codex 0.179.0 image directly from its [OpenAI release](https://github.com/openai/codex/releases/tag/rust-v0.179.0).
The pinned digest of `codex-aarch64-apple-darwin.dmg` is
`afc24b70c7020ef93158f86c25a6fe47865540d9bfc66cb2d37e2f19827df7e7`.
The image must be notarized under OpenAI's Apple Developer ID team
`2DC432GLL2`. The chosen terminal binaries retain their vendor signatures.
The separate [Codex license](https://github.com/openai/codex/blob/rust-v0.179.0/LICENSE)
and vendor component terms continue to apply.

## Python fetched directly from its publisher

The default archive contains a fixed download recipe for the unmodified
[Python 3.14.11 macOS package](https://www.python.org/downloads/release/python-31411/).
The exact input is `python-3.14.11-macos11.pkg` with SHA-256
`ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9`.
Before opening Installer, the launcher checks the digest and Apple package
trust for Python Software Foundation, team `BMM5U3QVKW`. It rechecks the
installed framework identity and Python/SQLite behavior before AreXoN intake.
The original installer supplies its own notices and terms.

The [PSF Python license](https://docs.python.org/3.14/license.html) permits
CPython redistribution subject to retaining the license and copyright notices.
It also identifies incorporated software governed by separate terms. The
inspected vendor package contains regular and free-threaded frameworks,
documentation, optional install components, dynamic OpenSSL, ncurses and zstd
libraries, Tcl/Tk, embedded SQLite and liblzma/libmpdec, and vendored archives
and test data. The package contains pip 26.3, a setuptools 84.2.1 test wheel
and two example wheels. Selecting a subset in Installer leaves these materials
present in the original downloaded file.

The [component ledger](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/main/docs/legal/fs-p02-components.csv) and [repository notices](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/main/THIRD_PARTY_NOTICES.md)
record outstanding attribution and source-conveyance work for test data and
nested vendor wheels, including the LGPL-family autocommand entry and MPL
material. The default delivery therefore leaves redistribution of the complete
PSF binary package to its publisher. The optional assembler input for the exact
vendor package is for private offline rehearsal. That form remains outside the
distribution recipe while the exact-artifact rights review is open.
