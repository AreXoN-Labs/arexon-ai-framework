# BP04 ETAP02: rebuilt runtime and current qualification

**PARTIAL overall; local owned operational fixture PASS.** No BP05, merge,
publication, system Python/Homebrew change or old SQLite admission. Owner approved
the recovery plan and execution. This report separates current execution from
historical47-case/46-required-skip CI and the earlier52-case local log.

Source checkpoint8ba2b0f76103fb321601bfc5423da8a9778a0829 plus reviewed uncommitted
maintainer tools/documentation. [Machine results](bp04-runtime-qualification.json),
[all11limitations](foundation-limitations-matrix.md), [CSV](foundation-limitations-matrix.csv)
and [recovery procedure](../development/bp04-runtime-recovery.md) retain exact scopes.

## Runtime and build evidence

The cached official CPython3.14.11 source SHA256 was rechecked before execution:
`700b6544c39dab58dcde2d9358e77a3408995aa1bf9fa6eb51105432fe4e6335`.
It matches the [official release metadata](https://www.python.org/downloads/release/python-31411/).
Sigstore verification remains **NOT_RUN**: no admitted installed verifier exists;
no verifier dependency was silently installed. Digest correspondence is not a
completed publisher/transparency-log verification.

One build used the existing explicit Clang21.0.0, SDK26.5, a fresh allowlisted
environment, no network/ensurepip/pkg-config discovery and serial make/compileall.
No Homebrew native input appeared in the73checked Mach-O dependency command lists.
Upstream make does not quote prefix paths with spaces: the reviewed tool used an
owned space-free logical prefix/DESTDIR, then moved its own staged tree to the
owner-approved persistent Framework directory. Fresh getpath/import/fingerprint
checks passed at the final path. This is a new candidate; no old receipt was reused.

Current executable SHA256:
`66f0f96379933b64e165d8bcc4dd2bce8ca7804383a98e0a35142448b8a0a263`.
Runtime code-inventory SHA256:
`aa96ffe9941cd0c9cc710950f92d4ee8a01571e6844a3fa7dac9290fa0194da4`.
All8426built files/links were rechecked after product/native tests, with zero drift.
The bootstrap code inventory separately covers7561code files; denominators differ.

The initial read-only profile stopped at ancestor metadata needed by Path.resolve.
The original failure is preserved. An independent review approved four literal
ancestor metadata exceptions while denying their directory data/listing. The new
profile passed six negative controls in each of parent and child: out-of-Framework user-file reads (an owned same-UID canary),
ancestor listing, runtime/source/outside writes and network. Runtime and source
remained read-only during qualification. This bounded sandbox is not general
untrusted-worker or hostile-root isolation certification.

Six optional modules are missing: `_gdbm`, `_hashlib`, `_lzma`, `_ssl`, `_tkinter`,
`_zstd`. No repairs were installed. Relocated idle/pydoc/config script shebangs and
sysconfig build-prefix metadata retain the logical prefix and are **not qualified
entrypoints**. The admitted fixture uses the actual absolute `bin/python3.14 -I -S`
vector. No general Python SDK or redistributable runtime bundle is claimed.

## Current installed product results

| Suite | Declared | PASS | Platform N/A | Required skips | Failures/errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| BP01 | 29 | 29 | 0 | 0 | 0 |
| BP02 | 29 | 29 | 0 | 0 | 0 |
| BP03 | 24 | 22 | 2 | 0 | 0 |
| BP04 | 52 | 51 | 1 | 0 | 0 |

These are current actual installed-wheel executions:134declared cases,
131PASS+3genuine Windows-only N/A. No mandatory local product case was skipped.
All52BP04methods are traceable in the acceptance matrix. They include descriptor
lifetime, held validation snapshots, journal-switch refusal, exact rights/CAS/edges,
concurrency, integrity, backup cancellation/verification/restore and truthful crash/
post-COMMIT behavior. Native/Windows/hosted qualification remains separately bounded.
Three additional maintainer tests passed for foreign-source rejection, symlink
rejection and occupied-destination preservation; they add no BP04/product capability.

Actual wheel69679B, SHA256
`4ca94f9b4b2b636ddb22c7e5fa1476ed32e27b31272e2ff9daa1774287e0b531`.
All26application payloads equal current source; all30non-self RECORD entries verify.
Installation/uninstallation passed, including the measured install. There is no
retained application service. The existing pinned setuptools wheel was explicitly
supplied; no default backend fetch, pip or extra runtime dependency was used.
Seven runtime-diagnostic starts had median966.3875ms; this is a fresh larger runtime
inventory, not an equivalent-baseline comparison or a model/token benchmark.

## Native SQLite, concurrency and recovery

Actual SQLite3.54.0 source:
`2026-04-09 12:25:13 8fa8248e303219400c646a885e36dfc52eae33d83f4412e3f369b2be5373aapl`.
Options SHA256:
`71d63d9a75885c21c63c7a2cbeab0530690700f9fdb8e31b174fd6a249b2c446`.
The actual extension hash is in the machine report. Loaded C API identity matched
the binding; default VFS is `unix`. The OS provider image has no independently
readable file digest. Vendor authenticity/backports and physical filesystem/power-loss
assurance remain PARTIAL/NOT_RUN. The current3.51.3floor is unchanged.

Native research: **13PASS+1PARTIAL**. Six SQL primitive checks, actual two-process
CAS winner/conflict, writer exclusion/descriptor lifetime, held journal snapshots,
FULL readback, backup/restore payload/integrity and cancellation passed. Abrupt
uncommitted and post-COMMIT exits recovered32expected rows. The required forced-
termination subcase remains **BLOCKED/NOT_RUN**, with `child_started=false`; the
previously denied operation was not retried. No self-exit substitute or power-loss
claim was used. Idle external WAL switching remains possible and correctly refused
by C06; host-wide WAL exclusion is not proven. Older profiles remain NOT_ADMITTED.

First native invocation failed before checks because the minimal snapshot omitted
`candidate-builds.json`. The exact fixture was added; both invocation records were
retained, without rerunning successful product cases. The raw diagnostic generator
also mislabeled its public-flow gate as below-floor BLOCKED even for this above-floor
control. The public projection explicitly annotates that error; the helper does not
exercise public flows, while the separate installed suite does. A later metadata-
only generator correction is not attributed to the old executed hash/result.

## Disk, recovery and retention

Measured filesystem free bytes:79052800000before build,77824000000after build,
76185600000after qualification/recovery packaging. Concurrent host activity is
included in those volume totals; it is not attributed solely to this task.
Direct owned allocated sizes: runtime310878208B, durable source/recovery data
26038272B, single workspace287821824B. APFS allocation does not promise reclaimable
physical bytes. The product snapshot is712388B/57files, extended by one exact
research fixture for the native invocation; no full repository/.git copy was made.
The required BP01 cache attack used an owned temporary runtime clone, removed by
the harness. Peak/transient footprint was NOT_MEASURED; the figures above are
retained sizes, not a claim that no temporary clone existed.

Persistent recovery contains the pinned source, reviewed tool, exact build/file
manifest, identity/sandbox evidence and build instructions. The actual build was
performed once; a second bit-identical rebuild is NOT_RUN. New generations require
fresh destinations, matching toolchain intake and fresh qualification. No automatic
retry, dependency download, global configuration change or overwrite is provided.

Runtime/source/wheel/manifests/results are KEEP with evidence/rollback hold. The
owned workspace is regenerable after the proven build but remains held for review/
owner acceptance. Only existing harness-owned disposable fixtures were torn down.
No TTL or automatic deletion was enabled. Private retention evidence accounts
for all owned top-level artifacts and exact local policy context.

CPython PSF/historical notices and bundled Expat terms were read and preserved.
Native Apple/codec/SDK and backend-vendor rights remain separate incomplete gates;
no blanket MIT or redistribution clearance is claimed. All11durable limitations
remain open with cause, user impact, remedy, acceptance, tests and historical/current
evidence separated in the matrix. Final independent read-only AI review passed
within the code/evidence/document scope, with no remaining actionable finding.
It checked wheel/RECORD/source correspondence, native-image hashes, suite counts,
both native attempts, snapshot identity, matrix consistency and finite patterns.
Corrections clarified current/historical generator evidence, same-UID probe scope,
complete FND-L09 remedy, private retention context and build documentation.
Review does not waive missing qualification or constitute human GitHub approval.
This author-written closure record does not independently review itself; final
document fingerprints remain in the private evidence record.

## Unchanged87-capability implementation accounting

Maintainer recovery and qualification add no product rows or status promotion.
Functional, platform and ECC qualification remain separate in the [full register](capability-progress.md).

| Phase | Total | NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | PARTIAL | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 78 (89.66%) | 3 (3.45%) | 0 (0.00%) | 0 (0.00%) | 6 (6.90%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 3 (33.33%) | 0 (0.00%) | 0 (0.00%) | 6 (66.67%) | 0 (0.00%) |
| MVP | 8 | 8 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 32 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
