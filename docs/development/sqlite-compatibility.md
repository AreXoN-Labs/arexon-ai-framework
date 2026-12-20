# BP04 SQLite compatibility decision

**PARTIAL — research authorized by the owner; no older product build admitted.**
Production admission is unchanged: SQLite>=3.51.3 plus exact source/options and
capability checks. This document proposes a bounded way to qualify older native
builds, not an exception that declares them safe. No system library is replaced.
No architecture component, record, interface, table or ADR is added or removed.


## Hosted BP04 product runtime

The hosted matrix prepares isolated interpreter inputs for BP04 without
changing the product minimum. POSIX compiles the digest-pinned SQLite 3.55.0
amalgamation into the matching pinned CPython source build. Windows copies the
hosted x64 interpreter and checks the location and digest of the official
SQLite DLL inside that copy. Neither input replaces the system interpreter or
the stock runner SQLite used for the separate historical experiments. The
workflow checks the loaded source ID, provider version and the explicitly
compiled POSIX options. The native source and runtime licenses remain separate
from the AreXoN wheel. [SQLite 3.55.0 source identity](https://sqlite.org/releaselog/3_55_0.html)

The Windows product path is for locally attached NTFS and an operator-admitted
owner-only directory. It holds directory handles across the namespace, rejects
reparse points and verifies the owner and protected DACL at private directory
boundaries. It does not expose a generic Windows source reader. Scope still
requires a trusted host that excludes hostile same-user writers. The
[qualification PR](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/21)
records executed checks and their limits.

## Why the current product refuses stock runtimes

[Stage05 technology policy](../specification/stage-05/technology-qualification.md)
and its [machine policy](../specification/stage-05/technology-versions.json) explicitly
separate a3.37.0 feature floor from a3.51.3 admission floor. The latter was selected
for the WAL-reset fix. `SQLiteBuild.check` in `src/arexon/state/__init__.py` implements
that floor before any on-disk database operation; `build_witness` in
`tests/test_bp04.py` reports a mandatory BLOCKED skip on earlier versions.

The observed stock SDKs use3.46.1 on Linux and3.50.4 on macOS/Windows. Thus green
product jobs currently prove installation and eligible regressions, while positive
state cases remain unexecuted. Windows additionally lacks the safe state/source
namespace backend. Raising a CI label cannot resolve either condition.

## Minimum functionality versus qualified product policy

| Requirement | Actual use and source | Minimum/capability conclusion |
| --- | --- | --- |
| STRICT | All9tables in `src/arexon/state/001-initial.sql`; typed PKs and constraints | Syntax floor3.37.0; do not emulate by dropping constraints |
| JSON | json_valid/type/extract CHECKs bind bodies to typed columns | JSON1 must be compiled and usable with trusted_schema=OFF; JSON defaults on from3.38.0 but can still be omitted |
| Atomicity/integrity | BEGIN IMMEDIATE, COMMIT/ROLLBACK, FK, immutable CAS and exact revision edges | No3.51-only SQL is used; probe actual constraints, not just syntax |
| Defensive connection controls | trusted_schema=OFF, extension denial, ATTACH denial, bounded SQL/value lengths | Actual Python binding and native build must expose working controls/readback; omitted extension loading is checked explicitly |
| Backup | Connection.backup, separate source/destination, integrity/FK/history checks | Backup API required; raw copy of a live DB is prohibited |
| Durability | DELETE journal, FULL sync, local owned namespace | WAL is refused; actual filesystem/locking/flush behavior still requires qualification |
| Recovery | New namespace/instance/epoch/fence, no grants or eligibility replay | No new SQLite syntax; no implicit hot-journal repair or system rollback |

**Functional SQL feature floor:3.37.0 with required JSON1 and binding capabilities.**
This is a necessary lower bound, not a claim that a3.37 build or all later versions
are qualified. No3.37 product run was performed. There is no single version number
that proves security, durability, native binding availability or OS compatibility.
**Current executable product minimum remains3.51.3.** Lowest proposed compatibility
candidate is the observed3.46.1 build;3.50.4 is a second exact-build candidate.

Primary references, read2026-12-13:
[STRICT](https://sqlite.org/stricttables.html),
[JSON default change](https://sqlite.org/releaselog/3_38_0.html),
[WAL-reset](https://sqlite.org/wal.html#walreset),
[3.51.3 fix](https://sqlite.org/releaselog/3_51_3.html).
WAL-reset requires WAL and competing write/checkpoint activity; BP04 refuses that
mode. This makes the original universal WAL floor broader than this specific
execution profile. It does **not** clear other native correctness/security bugs.

## Independent integrity defect and correction

Manufacturer guidance on [raw close and POSIX locks](https://sqlite.org/howtocorrupt.html)
requires avoiding raw DB descriptor lifetimes that overlap a live SQLite connection.
The earlier `_files` header check violated this invariant. An audit-hook regression
failed against the earlier actual installed wheel. Local Apple VFS did not exhibit
exclusion loss in the separate two-process experiment; no corruption is claimed.

The C06 correction registers managed connection inode lifetimes, serializes raw
intake with registration, and uses stat-only checks during a live lifetime. Owned
cursors are drained before native close and repeated close is harmless. Backup
connections close even when opening the destination fails; completed-target hashing
and backup intake refuse another live managed connection. Restore closes its source
before snapshot rehash. Tests cover the failure and exclusion boundaries.

The trusted host must ensure C06 owns all connections to these files in-process;
unmanaged connections, a second SQLite library, hostile ancestor writers and broken
filesystem locks are outside admission. A higher version does not cure unsafe raw
file handling. The fix preserves schema, durability and exact capabilities.

## Known-issue applicability: qualification remains incomplete

- 3.46.1 predates the [3.49.2 correctness fixes](https://sqlite.org/releaselog/3_49_2.html).
The owned schema has no redundant UNIQUE index containing a complete PK; the
current recursive invalidation and PK/IN queries have targeted differential probes.
These probes do not establish that every native optimizer path is unaffected.
- 3.46.1 also predates the [unix-dotfile hot-journal fix](https://sqlite.org/releaselog/3_47_0.html).
Effective VFS/locking protocol must be established before qualification. The product
refuses hot journals rather than silently repairing them; that alone is not a full
filesystem/VFS assurance argument.
- Both targets predate later fixes catalogued in the [manufacturer security register](https://sqlite.org/cves.html).
C06 exposes only owned static SQL and framework-origin protected state. It does not
use FTS, RTree, session changesets, arbitrary SQL, hostile views or arbitrary foreign
DB intake. That reduces exposure, but a header/digest is not proof that a foreign
DB is safe. Every relevant fix must receive an explicit reachability/backport review.
- A vendor version string, including the local Apple3.54.0 string, does not by itself
prove correspondence to an upstream release or inclusion of a fix. Source/options,
loader origin and vendor patches remain distinct evidence.

Research-only `tools/probe_sqlite_contracts.py` exercises the unchanged packaged DDL,
CAS/history, actual recursive invalidation SQL, type/NULL/FK negatives, backup and
separate-process writer exclusion. It never imports the product or changes its
admission. Results are primitive evidence, not product qualification; the intentional
raw-FD negative control may reproduce exclusion loss without writing data. Exact
runner/build observations are retained in the BP04 report/CI artifacts.

## Actual research outcomes

[Immutable experiment checkpoint9e3b9ed](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/9e3b9ed8f784163b213ab997fb1fa04ec3f87bfa),
[CI run49157483527](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49157483527)
and [raw sanitized observations](../reports/bp04-sqlite-probes.json) pin all3hosts.
Each ran6SQL primitive checks successfully on Python3.14.11. The stat-only
separate-process control held the writer exclusion on all3hosts. Linux3.46.1
reproduced exclusion loss in the intentional raw-FD negative control (child exit
5BUSY before,0acquired after). macOS3.50.4 reproduced the same5→0 loss.
Windows raw-FD control is N/A. No data rows were changed and no corruption was
claimed. The Linux native source identifier ends in `alt1`: no upstream identity or
backport is inferred from its version. These experiments predate the C06 fix and
never execute product admission; they cannot qualify the corrected C06 backend.

## Options and consequences

| Option | Security and durability | Performance/resources | Installation and maintenance | Decision |
| --- | --- | --- | --- | --- |
| Adapt C06 admission to capability checks plus reviewed exact-build profiles | Keep STRICT/JSON/FK/DELETE/FULL and all negative gates; unknown or relevant unresolved defect denies admission | Small startup checks/manifest verification; no DB translation, service or extra runtime dependency; measure overhead | Reuse stdlib; no manual system-library changes; per-build/OS/VFS test and issue review must stay current | Recommended qualification path, pending owner acceptance and complete evidence |
| Semantic compatibility shim | Reimplementing STRICT/JSON/constraints risks divergent validation and atomicity | More branches and duplicated checks/query behavior | Higher maintenance/test burden despite small wheel | Reject; both observed versions already supply the SQL features. A thin build-admission layer belongs inside existing C06 |
| Own qualified Python+SQLite runtime per OS | Can pin a patched native build and one SQLite copy; still needs loader/signing/license/security/OS review | Larger download/disk footprint; native performance must be measured, not assumed | Simple end-user install if signed bundles exist; significant build/release/update/rollback work in C09 | Optional fallback, not an automatic dependency or a system-library replacement |
| Retain universal3.51.3 floor alone | Does not resolve application lock misuse or prove all newer builds safe | Current code remains small | Blocks stock SDK state tests and beginner installation on the observed hosts | Keep as current policy until replacement is approved; insufficient long-term compatibility solution |

No pysqlite/APSW dependency, second loaded SQLite copy, pip bootstrap, DYLD/LD path
override or manual replacement of system libraries is proposed. Bundled runtime
rights and vendor notices must be resolved before distribution; no bundle is
qualified or redistributed by this investigation.

## Owner decision and retained qualification gates

The owner accepted **SQ-COMPAT-01 for research, necessary qualification mechanisms
and tests only**. Product admission remains unchanged until positive qualification
and a separate final decision. The following proposed profile gates are research
criteria, not active product exceptions:

1. Keep the existing default>=3.51.3 path and fail closed for unknown builds. Add
an explicit reviewed compatibility-profile path for exact source/options/native
artifact/OS/architecture/VFS identities; initial research candidates only3.46.1
Linux and3.50.4 macOS/Windows. No wildcard version allowlist or unknown backport.
2. A profile starts NOT_ADMITTED. Preserve the functional3.37+JSON/binding feature
checks and unchanged9-table schema. Require current issue applicability review,
managed-descriptor fix, native trust boundary, and all mandatory positive/negative,
concurrency, backup/restore/crash, installation/uninstallation tests for its scope.
Required skips block admission; Windows state remains blocked independently.
3. Run candidate qualification in an explicitly isolated synthetic environment.
Only after evidence and independent review may a specific profile become admitted.
Unknown/relevant unresolved native risk remains BLOCKED; owner approval of this
proposal is not a waiver of integrity or security requirements.
4. Extend the existing source/options witness and C09 qualification artifacts with
profile identity and revocation/update rules; no new component or runtime service.
Any new SQL, SQLite feature, VFS, build or client integration invalidates the relevant
profile evidence and requires requalification. Never silently migrate/convert WAL.
5. Keep an optional qualified per-OS runtime as fallback when stock builds cannot
safely qualify. No system-library edits, no global install, no runtime download as
a side effect. Bundle distribution is a separate artifact/license acceptance gate.

The concrete policy change would amend Stage05 `technology-qualification.md` and
`technology-versions.json`, plus `SQLiteBuild.check` and its negative tests; the
approved24records/22interfaces/9tables/C01–C09 remain unchanged. **None of these
admission-policy amendments has been applied.** The owner explicitly required
acceptance before changing approved contracts/architecture. Present this decision
with the evidence; do not lower the floor just to turn CI green.

## Impact on BP05–BP08

| Package | Safe independent work | Dependent acceptance/release gate |
| --- | --- | --- |
| BP05 | Reader page sequencing, changed-source negatives and portable task/metadata logic can be developed on the admitted fixture after BP04 acceptance | Durable task/context/cache observations require qualified C06; no stale evidence reuse on an unadmitted platform |
| BP06 | Author/reviewer identity and deterministic recipe/gate evaluation do not need a new DB engine | Persisted verification/trust decisions require corrected C06 atomicity and build profile; a historic PASS never creates current trust |
| BP07 | Publication scan and honest unavailable-token handling remain independently testable | Persisted counters/budgets/audit events need CAS/idempotency and qualified state; all retries/children remain accounted for |
| BP08 | Existing offline install/use/uninstall and exact support table can be prepared | Every supported platform/build must pass required positives and regressions with no mandatory skips; native/build rights and optional runtime bundle gates remain. Unknown cells are unqualified, not portable-by-assertion |

Research qualification proceeds inside BP04 under the explicit owner decision.
BP05 remains stopped until separate BP04 acceptance. No BP05 implementation has started. No final model benchmark,
token-savings claim, Stable1.0 qualification or ECC parity is implied.
