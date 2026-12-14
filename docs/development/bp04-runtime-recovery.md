# BP04 runtime recovery: investigation and approval proposal

Status: **APPROVED AND EXECUTED / QUALIFICATION PARTIAL**. The owner accepted this
plan; the [current ETAP02 result](../reports/bp04-runtime-qualification.md) records
the actual rebuilt runtime, tests, scope and remaining limits. This procedure does
not itself grant admission. BP05, PR11 merge and publication remain stopped.
Source checkpoint:8ba2b0f76103fb321601bfc5423da8a9778a0829.

## ETAP01 findings (historical, before reconstruction)

The earlier CPython3.14.11 was a locally compiled disposable runtime, not a global
installation or a version-manager environment. Private BP01 pre-build identity and
checkpoints locate its absolute executable and record binary SHA256
`1380704d334238233327dd5f285ec47ae5a32ff54fba25a5648ca687c506cbea`.
Its entire former temporary parent is absent. The source archive and qualification
reports survive. **The disappearance mechanism, actor/event and time are UNKNOWN.** No deletion
receipt was found in the scoped project evidence; temporary placement is a
continuity weakness, not proof of OS cleanup or an iCloud deletion. A missing
optional local diagnostic log does not justify a broader private-session search.

Bounded discovery found no matching ready runtime in the project venv locations,
standard pyenv/asdf/mise/uv Python roots, common user Conda/virtualenv roots or
Python.org framework location. Homebrew has3.14.6; Apple's developer Python is
3.9.6. Neither meets the3.14.11policy floor. Manager executables other than uv were
absent from PATH; uv's existing cache contains interpreter metadata, not a discovered
3.14.11installation. Other projects' environments were not traversed or changed.

Python.org currently lists [3.14.11, released2026-12-08](https://www.python.org/downloads/release/python-31411/),
source and macOS installer. The existing source archive is24249692bytes, SHA256
`700b6544c39dab58dcde2d9358e77a3408995aa1bf9fa6eb51105432fe4e6335`,
matching the official release page; its header declares a final3.14.11. Its logical
uncompressed files total118295708bytes. No archive extraction or execution occurred.
Sigstore is linked by the release page, but signature verification is **NOT_RUN**;
the browser tool could not deliver the bundle. HTTPS digest correspondence does not
replace publisher/signature verification or a native trust boundary.

CI artifact metadata for runs49115411307 and49159758910 still lists five unexpired
artifacts each, with expiry2027-01-12. Existing local final BP04 artifacts contain
five pure-Python product wheels and20JSON reports, with no interpreter/native
payload. They can identify historical product bytes, but cannot restore CPython.
No artifact download, CI dispatch or remote mutation occurred.

| Recovery option | Decision |
| --- | --- |
| Existing exact runtime/venv | None found in the bounded search; do not borrow another project's environment |
| Cached official source | Recommended candidate; reuse measured source, one build, new qualification |
| Official macOS installer | Available, but ordinary installation introduces a shared framework; isolated extraction/relocation is separately unqualified and not proposed |
| CI product artifacts | Useful historical wheel/report evidence; no interpreter to restore |
| New version-manager/standalone distribution | Additional provenance/native inputs and installation; no automatic adoption |

## SQLite identities and limits

| Scope | Exact observation | What it establishes |
| --- | --- | --- |
| Historical local3.14.11 | Apple SQLite3.54.0; source `2026-04-09 12:25:13 8fa8248e303219400c646a885e36dfc52eae33d83f4412e3f369b2be5373aapl`; extension SHA256 `149d5b179625810134d0aedb12587da83d011fc03ca4d79381507478532c2bf3` | Existing installed-test report; historical VFS/provider binary authentication was not recorded as qualified |
| Current Apple developer Python3.9.6 | Same3.54.0 source and compile-options digest; C API matches binding; default VFS `unix`; provider identifies `/usr/lib/libsqlite3.dylib`, with no independently readable image file | Current OS-provider observation only; shared-cache/provider image digest and patch authenticity remain unqualified; Python is below floor |
| Current Homebrew Python3.14.6 | SQLite3.53.4; source `2026-07-24 19:02:57 bf7c7f30031888f4e796e429ab3978879485813aaca6f641c7b33e4e09459bcc`; provider `libsqlite3.3.53.4.dylib`; default VFS `unix` | Separate existing provider, not a replacement or product grant |

Historical and current Apple compile-options SHA256 is
`71d63d9a75885c21c63c7a2cbeab0530690700f9fdb8e31b174fd6a249b2c446`;
Homebrew's is `99d80fee03818112b412ae76c1b334602ab6b6de6899610155a90a043ed5bbbc`.
Digests use sorted options encoded as compact JSON. Full option lists and current
provider/extension hashes remain private evidence. Apple options include
OMIT_LOAD_EXTENSION, THREADSAFE=2 and SEE/codec flags; upstream public-domain status
does not clear Apple's additional code. No provider is authenticated by a version.

The old checkpoint records an initial SDK/linker mismatch and a successful explicit
toolchain/SDK26.5 path. A26.5SDK is currently present, but its SQLite header says
3.51.0; the running Apple library says3.54.0. Default Xcode SDK is now27.2. Never
infer loaded-library identity or admission from an SDK header or silently switch
toolchains. Exact old configure arguments/toolchain identity are not fully retained.
New build hashes and receipts must therefore be qualified afresh. Read-only SDK
discovery also emitted FSEvents/cache-confstr warnings, including errno5; these are
tool observations, not proof of iCloud failure or a reason to retry a blocked build.

## Accepted recovery procedure and repeat conditions

1. Reuse the cached official CPython3.14.11 source. Complete available publisher/
signature checks and record unresolved provenance gates before execution. Preserve
the source, notices and old reports; do not download another SDK or runtime by
default. No pyenv/uv/Conda bootstrap or Python.org system installer is proposed.
2. Use one persistent Framework-only runtime prefix outside Desktop/cloud-sync and
temporary-cleanup roots, with private ownership, no links and a local filesystem.
The exact machine path is specified in the ignored approval plan. It must not be a
global PATH entry or another project's environment. Later writes require effective
host authorization; plan approval does not override the filesystem sandbox.
3. Use one owned build workspace and a small allowlisted source/test-fixture
snapshot. Do not copy the full repository or existing environments. Use the already
installed explicit compiler and a reviewed compatible SDK; record their identities
before use. Keep process-local build variables and a restricted tool PATH, disable
pkg-config discovery, ensurepip and network. Start each build subprocess with a new
allowlisted environment: explicit PATH, owned TMPDIR, locale and deterministic
timestamp, plus reviewed compiler/SDK/deployment flags only. Do not inherit
CPATH/C_INCLUDE_PATH/CPLUS_INCLUDE_PATH, LIBRARY_PATH, CFLAGS/CPPFLAGS/LDFLAGS,
CONFIG_SITE, PKG_CONFIG_*, DYLD_* or PYTHON*; any necessary value must be an explicit
reviewed manifest input. Do not link Homebrew libraries by
implicit discovery or change xcode-select, shell startup, Homebrew or system Python.
4. Build a conventional isolated CPython with the existing no-pip/no-required-SSL
research scope. Missing optional modules remain explicit; do not install repairs.
For a final prefix containing spaces, use the reviewed maintainer tool's space-free
logical prefix and owned DESTDIR, then qualify the relocated interpreter. Never
pass the spaced final prefix directly to the unquoted upstream install recipes.
`COMPILEALL_OPTS=-j1` prevents upstream's default all-CPU installation bytecompile.
Measure workspace growth; only one build tree and one runtime prefix are planned.
Source size is measured above; peak/transient build footprint is NOT_MEASURED.
Current owned retained sizes are in the ETAP02 report. Start
with one compilation worker and reassess resources before increasing concurrency.
5. Before product execution, inventory executable/stdlib/extensions/loader images,
dependencies, notices, actual SQLite C API/source/options/default VFS and filesystem.
Use the existing host-enforced read-only/no-network admission procedure and fresh
receipts. Keep the existing Apple provider in place; no copied dylib, second SQLite
binding, loader override or system-library replacement. Unknown native evidence
blocks its corresponding admission. This is a new candidate, not resurrection of
the old binary's qualification.
6. Only after the approved runtime is rebuilt and admitted, enter the owner's
ETAP02: installed52-case BP04 suite and full BP01-BP03 regression, lifecycle,
integrity/concurrency/backup/recovery and eligible native research, then independent
review. Pass the already cached, digest-verified setuptools84.2.1 wheel explicitly
through `tools/ci.py --backend-wheel`; omitting it triggers a network fetch and is
not this plan. POSIX expects the one genuine Windows-only N/A; Windows positive state
remains independently blocked. Preserve prior forced-termination BLOCKED; do not
retry it without changed authorized host conditions or relabel self-exit as PASS.

Retain an immutable runtime/input manifest and qualification reports in durable
project evidence. Disposable builds/test apps can later be removed only by owned
identity-checked cleanup; keep the admitted runtime outside temporary cleanup.
Rollback revokes the new runtime's admission and removes only its unchanged owned
files. No automatic alternate runtime/library download or floor change is allowed.

## License and acceptance scope

The cached CPython LICENSE was read in full: PSF2 with retained historical notices;
bundled Expat COPYING was also read and requires its copyright/permission notice.
Incorporated software has additional terms. Preserve the LICENSE and inventory the
actual modules/native dependencies built. [Python's license documentation](https://docs.python.org/3.14/license.html)
does not make the entire runtime MIT. Original [SQLite is public domain](https://sqlite.org/copyright.html);
Apple's patched/codec-enabled provider and SDK/toolchain need their own rights and
provenance evidence under the [applicable Apple terms](https://developer.apple.com/support/terms/).
The existing setuptools84.2.1 backend remains build-only, with separate vendored
notices; no redistributable runtime/backend bundle is approved. FND-L04/L05/L09-L11
remain open. No completed legal, native-security or platform certification is claimed.

The owner approval gate is explicit: **accept this recovery plan before any build
or installation**. That gate was met for this reconstruction; it is not blanket
authorization for future native inputs or generations. The current [11-limit matrix](../reports/foundation-limitations-matrix.md)
separates historical and fresh evidence. Source signature, vendor/rights and blocked
test limits are not waived by owner approval. The persistent recovery record pins
source/toolchain/tool/file identities. A fresh destination is required for a new
build; no overwrite, implicit download or automatic failed-step retry. Bit-identical
rebuild is NOT_PROVEN. Use the actual absolute interpreter; relocated auxiliary
script shebangs/build-prefix metadata are not qualified general SDK entrypoints.
