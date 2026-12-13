# Technology qualification and version policy

Qualification: **PARTIAL**. Values below specify intended admission; product runtime/
platform support remains NOT_RUN. [Machine policy](technology-versions.json) separates
language compatibility, per-branch patch floors, recommendation and actual fixture
runtime. No broad ecosystem research was reopened.

| Python branch | Observed maintenance | Specified patch floor | Decision |
| --- | --- | --- | --- |
| 3.12 | Security phase, scheduled through 2028-10 | 3.12.16 | Minimum language branch; autocommit API and required stdlib features available |
| 3.13 | Security phase, scheduled through 2029-10 | 3.13.18 | Additional intended test branch |
| 3.14 | Bugfix phase, scheduled through 2030-10 | 3.14.11 | Recommended implementation/release candidate |
| 3.15 | Newer maintained branch | 3.15.3 observed | Forward candidate, not initially claimed supported |

Sources: [maintenance policy](https://devguide.python.org/versions/) and
[release documentation index](https://www.python.org/doc/versions/), observed
2026-12-13. Security-only branches may not provide fresh installer binaries; a
version number is not an available or admitted platform artifact. Raising/lowering
these floors requires recorded security/support evidence, not an automatic latest
lookup. Each actual release must record Python binary/stdlib/loader identity, OS,
architecture and module build options; tested cells only become supported.

## SQLite, JSON and TOML

SQLite **feature floor 3.37.0** supplies STRICT tables. Proposed admission floor
**3.51.3**, recommended candidate **3.55.0**: the former clears the documented WAL-
reset baseline, not every security or correctness risk. Exact build/source/options
and current security review still gate shipping. V1 accepts DELETE/FULL only;
never silently convert an existing WAL/foreign store. See [STRICT](https://www.sqlite.org/stricttables.html),
[WAL-reset conditions](https://www.sqlite.org/wal.html#walreset) and
[release history](https://www.sqlite.org/changes.html). No unknown backport is assumed.

The stdlib sqlite3 module is optional; state commands require admitted SQLite plus
JSON functions, transactions/foreign keys/STRICT and backup support. `--version`,
`doctor runtime` and `status runtime` must remain usable without it and must not
initialize a DB. No package is installed automatically to repair a missing module.
JSON is RFC8259 under the stricter [project profile](data-schemas.md); JSONL is one
bounded envelope per LF-terminated line. TOML 1.0 uses stdlib tomllib; existing user
files are not rewritten. Additional runtime Python dependencies: **none**.

## Build and distribution

Select **setuptools 84.2.1, build-time only**, instead of hand-building wheel metadata.
Official [PyPI metadata](https://pypi.org/pypi/setuptools/84.2.1/json) states Python
>=3.10 and MIT. The chosen wheel URL/digest are in the machine policy. This is
metadata identity only: bytes, source correspondence, vendored/transitive notices
and security remain unqualified; no package was downloaded or executed here. The
observed release has no publishing provenance attestation. Complete intake before
executing the build backend. This does not block writing/testing independent core
source after owner authorization. No runtime SDK/validator/database-server is added.

An admitted build environment produces a wheel plus file/digest manifest and notices;
an isolated developer install uses the qualified absolute bootstrap vector. A normal
console-script/venv is not sufficient startup protection. Beginner bundled runtimes
remain a later per-OS artifact gate. See [installation](installation-specification.md).
Source/build/runtime/dependency rights remain distinct from the original MIT core.

## Actual evidence and updates

Current specification fixtures ran on Python **3.14.6 / SQLite 3.53.4**. This older
Python patch is not the selected product runtime; fixture results qualify only
schema/SQL artifact checks. Python 3.12/3.13/3.14 release matrices, native filesystem,
bootstrap, wheel/bundle and actual client tests remain NOT_RUN. Do not equate stdlib
API presence with installed module/OS behavior. Security patches update through
immutable reviewed manifests and qualification; no mutable fetch/self-update.
