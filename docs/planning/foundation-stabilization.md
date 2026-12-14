# Foundation stabilization and bounded BP05 authoring

**PARTIAL/HOLD — PBS direction accepted; A tooling repair executed, installed regression BLOCKED.
No merge, unadmitted runtime deployment or older SQLite admission.**

Current owner decision: B approved for macOSarm64/1024MiB and blocked by verifier/
isolation prerequisites; bounded local BP04 conditionally accepted. Restricted
synthetic/offline/FILE/metadata-only BP05 authoring is now authorized. See separate
[foundation results](../reports/bp04-fs-p03-b.md) and
[authored memory-only subset](../reports/bp05-authoring-01.md). Historical BP05 STOP
statements below are superseded only for that explicit scope; unqualified native
acquisition/state/client operations remain blocked.

Concrete stabilization plan for inherited BP01-BP04 limitations, not new product capabilities or BP05 authorization.

The original STAB-01-first sequence reached accepted local product results in
ETAP02. The ETAP03 dependency steps below refine the remaining scopes; they do
not replace the nine STAB identifiers or defer their feature-specific gates to BP08.

Historical pre-recovery prerequisite at local8ba2b0f: the previous isolated runtime/wheel was absent;
the available CPython3.14.6 was below the project's3.14.11floor. Installed tests
were NOT_RUN. Do not download/install a replacement as a side effect, reuse
stale artifact admission, lower the floor or retry previously denied process kills.
First establish an approved available runtime and exact artifacts, then use the
existing isolated pipeline without a full repository copy. Keep the52-case source
inventory, historical run23 log and older46-required-skip CI evidence distinct.
Native-helper CI is already configured for the three3.14.11cells; execution on
the local changes remains outstanding. [Verified resume scope](../reports/bp04.md#resume-audit-at-local8ba2b0f).

ETAP01 [runtime recovery](../development/bp04-runtime-recovery.md) was approved and
executed. [Current ETAP02](../reports/bp04-runtime-qualification.md) has a rebuilt
owned3.14.11fixture, complete local product regression and13PASS+1PARTIAL native
checks. All11limits remain open in the [cause/impact/test matrix](../reports/foundation-limitations-matrix.md).
Removal cause stays UNKNOWN; source signature/native authenticity/licenses and
forced termination remain incomplete. No BP05, merge or publication is authorized.

The87-capability denominator is unchanged. STAB identifiers are work packages for
existing limitations, not new capabilities. Required skips never count as PASS.

## FS-P03 — operative technical proposal

**PBS direction and A approved; A executed in bounded tooling scope.** The owner accepted FS-P02 as PARTIAL and rejected
its mapping-only FS-P03 follow-up. This section supersedes that follow-up and the
earlier execution queue. Original STAB IDs, eleven limitations, acceptance criteria
and87 capability IDs are retained. The [machine plan](foundation-stabilization.json)
contains implementation scopes, dependencies, tests and closure boundaries A–J;
the [gate matrix](../reports/foundation-limitations-matrix.md) assigns every limit.
A changes the runners/CI gate, not product/runtime code. [Executed results](../reports/bp04-fs-p03-a.md) and [concrete B execution order](bp04-runtime-package-b.md) retain the separate approval/trust/isolation gates.

### Decision: reuse a ready CPython distribution

Recommend **pinned Astral python-build-standalone (PBS), CPython3.14.11, GIL-enabled,
`install_only_stripped`, per OS/architecture**, composed with the existing C09
wheel lifecycle and isolated absolute entrypoint. Adapt C09 rather than operate a
Python distribution build farm. `uv` already consumes PBS and can be an optional,
separately admitted acquisition tool; it need not ship or run with the product.
Do not use implicit latest/system fallback, shell-pipe installation or user-global
Python management. This is a recommended target, not binary admission or permission
to replace the preserved runtime. [uv mechanism](https://docs.astral.sh/uv/concepts/python-versions/).

Fresh metadata observation on2026-12-14: [PBS20261211](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211),
source commit `8e4de408f39222dad5101bdc04cf8bab9e8e49b5`, provides these exact GIL assets:

| Target | Compressed bytes | Published SHA256, not publisher authentication |
| --- | ---: | --- |
| macOS arm64 | 24,114,347 | `fc033ff8bcac2d58601590d86883d681631f3482132c143672e7fc3179954c47` |
| Linux x64 glibc | 32,761,523 | `aaa35bdf0d0e1319bebdeb87b480c990ad47aecf3d76ac20bcfcb4f482907aaa` |
| Windows x64 MSVC | 23,769,276 | `5247f95c0eb3fa100b7b74257a224e4a82678c3454f006128c52ddff3ac22b50` |

Expanded sizes, startup/RSS/performance, actual binary SQLite/source ID/options,
VFS, loaded dependencies, signature/provenance and redistribution obligations:
**NOT QUALIFIED**. These three targets do not qualify other architectures or libc
variants. No archive was downloaded. The
[pinned dependency recipe](https://github.com/astral-sh/python-build-standalone/blob/8e4de408f39222dad5101bdc04cf8bab9e8e49b5/pythonbuild/downloads.json)
selects upstream SQLite3.55.0 (`sqlite-autoconf-3550000.tar.gz`, SHA256
`1d9c4569215c99f8e8e1c4a8aa405a89105de45bb1ce010a6bfba9dfa74049e8`).
This is positive feasibility evidence above the unchanged3.51.3 floor, not proof
that any binary has that provider. PBS documents that `_sqlite3` can include SQLite
without system `libsqlite3`; inspect the actual target rather than assume this.
[Linking mechanics](https://docs.astral.sh/python-build-standalone/technotes/).

**Alternative:** only if a demonstrated compatibility/security/license gate rejects
ready artifacts, maintainers build pinned CPython with privately pinned upstream
SQLite and deliver the result; users never compile. Reuse CPython/PBS build recipes
and existing recovery tools, not a new packaging platform. This costs a native
toolchain/build qualification per OS and ongoing patch/redistribution maintenance.
It requires separate approval; do not rebuild the working fixture now.

| Criterion | System-library runtime | Recommended pinned PBS | Maintainer-owned CPython + SQLite |
| --- | --- | --- | --- |
| Security/stability | OS patches help, but provider/patch identity varies | Exact artifact can be tested; upstream supply-chain and host boundary still need admission | Exact inputs controllable; all patch/build responsibility becomes ours |
| Repeatability | Weak across OS updates; venv does not pin native libraries | Stronger pinned payload; OS libraries/CPU/filesystem remain explicit dependencies | Pinned recipe possible; reproducible output must be demonstrated |
| Installation | Requires compatible Python/SQLite already present | Deliver qualified bundle; no compiler or version conflict for user | Same easy final bundle, expensive production process |
| Updates | Independent OS/Python changes can invalidate admission | Qualify new immutable generation; explicit activate/rollback through C09 | Rebuild/requalify all changed native inputs |
| Licenses | Do not redistribute OS images; Apple SQLite variants remain separate | PSF plus actual linked third parties; PBS build-project MPL is not a blanket payload license | PSF/upstream SQLite plus actual linked dependencies/toolchain obligations |
| Size/resources | Small app wheel; hidden host dependency | Three compressed sizes above; stripped symbols, selected payload; expanded/peak NOT_MEASURED | Potentially smaller custom payload, NOT_MEASURED; compiler scratch largest |
| Performance | Current local measurements apply only to current fixture | Upstream optimizations plausible; no comparative claim without measurement | Controlled build flags, no assumed gain |
| Maintenance | Low packaging effort, high platform drift | Lowest expected native build ownership; pin and qualify upstream updates | Highest expected native build/patch ownership |

Official CPython installers and Windows embeddable/NuGet/install-manager mechanisms
were considered. Embeddable Python is a useful minimal Windows mechanism and omits
pip/Tk, but does not solve all OS targets. CPython3.14.11's
[Windows recipe](https://github.com/python/cpython/blob/v3.14.11/PCbuild/python.props)
still selects SQLite3.50.4; official origin alone cannot admit it below the floor.
An official SQLite CLI/DLL download is not proof that CPython loads it; no
`DYLD`/`LD_PRELOAD` or blind DLL replacement workaround is proposed.
[Official embedding](https://docs.python.org/3.14/using/windows.html#the-embeddable-package),
[SQLite deliverables](https://sqlite.org/download.html).
APSW/pysqlite substitutions would change the C06 binding/admission contract;
PyInstaller would still inherit its input SQLite. No demonstrated need justifies
either backend substitution or a freezer now.

C01 contracts, C02 policy, C03 source identities, C04–C05 reader/context, C06 stdlib
`sqlite3` schema/authorizer/transactions, C07 capability boundaries and C08 CLI stay
intact. C09 composes an admitted runtime and app generation. No new core component
or Python runtime package dependency is required. Later87-capability growth can
add explicitly qualified capability dependencies; today's offline payload does
not promise all future modules, client integrations or performance.

### Minimum actual distribution

Ship only the original app wheel/installed app, isolated bootstrap/entrypoint,
one target's CPython executable and necessary interpreter library, the supported
stdlib payload, required extension modules including `_sqlite3`, their actual
non-system dependencies, owned receipt/inventory, LICENSE and exact third-party
notices/source offers where required. OS libraries remain host prerequisites,
not copied from the411-image process observation. Keep a conservative supported
stdlib set first; arbitrary import pruning from one trace is insufficient.

Exclude CPython tests/test wheels/data, `idlelib`/Tk when not used, compiler,
headers/static development archives, build backend, build objects/debug symbols,
benchmark fixtures, repository/audit payloads and unrelated native modules only
after proving they are outside the supported functional dependency closure.
Exclude `pip`, its installed vendors and `ensurepip/_bundled` when existing C09
verified-wheel installation works without them; `--without-ensurepip` alone is
not evidence of absence. Do not remove any member of the preserved working runtime.

This materially reduces the scope of L05: do not clear example/test wheels or
build-only vendors for shipment if no product delivers them. Retained/statically
linked HACL/Expat/libmpdec/Unicode and any OpenSSL/zlib/etc in the selected artifact
still require exact obligations; unused Python wrappers do not remove linked code.
Full-archive PBS metadata is distinct from install-only contents; obtain the
corresponding provenance/license metadata through an admitted bounded path rather
than assume `PYTHON.json` ships. [Archive layout](https://docs.astral.sh/python-build-standalone/distributions/),
[licensing](https://docs.astral.sh/python-build-standalone/running/#licensing).

### Repairs and technical dependencies

Hours are engineering planning ranges, not measured durations or delivery promises.
MiB are proposed **additional peak scratch caps**, not package-size measurements;
preserved runtime/evidence are excluded. Work serially, preflight available space,
retain one admitted input and one owned test generation, stop/replan if the cap
cannot cover mandatory tests. No repository clone or parallel native builds.
Shared prerequisite work is counted once; do not sum overlapping estimates.

| Order | Implementation and done condition | Dependency | Limit / closure | Hours; scratch cap |
| --- | --- | --- | --- | --- |
| A | Fix qualification exits: PARTIAL/missing mandatory cases fail; retain reports; typed per-case applicability rejects invented N/A | Existing reports/code | L02/L10/L11 false-green defect; IDs remain open | 6–12;20MiB |
| B | Integrate ready POSIX runtime into C09; installed product PASS, exact provider and permitted native results; required native BLOCKED keeps profile HOLD | A; independent artifact authentication before execution | L10/L04/L11 selected-profile progress; closure only with original evidence | 16–32/target;1024MiB |
| C | Real hosted macOS valid-pyc canary and redirect test executes, no relocation skip | B macOS runtime/bootstrap admission; separate hosted execution/publication approval | L02 can close on actual evidence | 4–8;1024MiB |
| D | Windows stage diagnostics, causal repro/fix or original reviewed residual treatment | Admitted Windows bootstrap runtime | L03; UNKNOWN never becomes causal PASS | 8–16 diagnostic timebox;128MiB |
| E | C02/C03 Win32 retained-handle backend plus C06 namespace qualification | Windows runtime and reviewed design | L06 can close only after real NTFS tests | 32–64;512MiB |
| F | Complete each claimed OS/interpreter/provider/native profile, including missing vendor cells | A/B; D/E for full Windows; C for hosted macOS; hosted approval | L01/L03/L04/L06/L10/L11 original scopes; L09 native subset | 12–24/target plus external blockers;1024MiB |
| G | C09 functional minimal bundle, exact shipped SBOM/notices and no pip/compiler requirement | B input; reuse FS-P02 ledger | L05 selected shipping scope only | 16–32 plus unresolved rights;512MiB |
| H | C03 real packed Git through admitted bounded raw plumbing; relation/config/resource negatives | C03; new native tool admission; E only on Windows | L07 packed subset; worktree/alternate/remote remain separate | 24–48;128MiB |
| I | C06 retained-object manifests/copy/restore with fresh authority and interruption handling | Exact state/VFS profile and object contract | L09 objects subset; hot-journal/physical guarantees separately qualified | 32–64 objects subset;256MiB |
| J | Real original-page transport/effective-profile delivery in its own functional package | Separate BP05 approval; H/E only for their source scopes | L08 per actual client/transport | 24–48 first transport;128MiB |

A is immediate; B's actual runtime/bootstrap admission enables C's cache tests;
its selected inputs enable G's assembly/rights work. A blocked state-native case
does not block independent code/ledger work on the preserved bounded fixture.
It still blocks full native acceptance and dependent distribution claims; no new
unadmitted runtime executes. Windows F has two substeps: **F0** admits the
runtime/bootstrap and native input identities without claiming positive Windows
filesystem/state; **F1** integrates full platform tests after D/E. Thus D/E depend
on F0, while only F1 depends on D/E; there is no runtime/backend dependency cycle.
F0 remains blocked if its actual authentication/isolation evidence is missing.
F integrates only its target dependencies. H is needed
before claiming packed Git; I before retaining/backing up object bytes; J belongs
to BP05 or later and is not a circular precondition to begin reader implementation.
Missing3.12/3.13 cells in L01 may remain open for a3.14-only implementation scope;
do not silently remove them or claim tested support. L05 distribution duties do
not prevent independent original-code development. Crypto in L04 remains BLOCKED
without genuinely new independently admitted trust evidence; no old verifier or
forced-termination retry, channel substitution or security waiver is authorized.

Tests per repair are specified in the machine plan. B/F/G change the runtime or
payload and therefore require fresh full installed BP01–BP04, wheel/lifecycle,
native/concurrency/integrity/metadata-recovery and import/loader/isolation evidence.
Product PASS and native profile acceptance are separate results: blocked required
native tests keep the profile HOLD even if the product suite passes. Recording
partial technical progress never closes a required native gate.
E adds real Windows reparse/ancestor/race/case/volume/cancellation tests. H adds
actual packed objects and hostile config/filter/fetch negatives; I adds object
corruption/missing/extra/interruption/revocation tests; J adds original-page and
effective-override negatives. Each completed repair requires independent review.
Reuse unchanged accepted evidence; do not rerun product suites for this plan.

### BP04 exit and BP05 entry

Keep four explicit results: **local product**, **native profile**, **platform/hosted**
and **distribution**. Local product is already owner-accepted PASS (131PASS,
3 genuine Windows N/A; BP04 inventory52, local51PASS+1Windows N/A). No known local
descriptor/snapshot integrity defect remains. Native13PASS+1PARTIAL and full
BP04PARTIAL/HOLD stay unchanged. A green job with required skips is not acceptance.

Exit from stabilization of a named scope requires exact installed artifact/runtime,
no unresolved integrity/security defect in that scope, every mandatory applicable
test executed, independent review and owner acceptance. Native profile also needs
actual provenance/loader/VFS/isolation/patch admission; platform needs its real OS
tests; shipping needs its actual payload rights. An unresolved requirement blocks
its dependent operation. Previously blocked forced termination stays BLOCKED and
physical power loss NOT_RUN; neither can silently become a full recovery PASS.

Recommend a separate owner decision accepting **bounded local BP04** as the
dependency for **local synthetic offline BP05 development**, after A and focused
review of that boundary. Existing admitted fixture, FILE/bounded source scope and
metadata-only recovery remain the limits. This is not permission for production
native inputs or unadmitted clients/builds. Native state actions keep their actual
admission requirements; Windows positive work needs E/F; new provider persistence
needs B/F; full-object effects need I. L01/L02/L03/platform-only L10, distribution
L05, extended Git L07 and future delivery L08 need not all close first. L04/L09/L11
security/integrity requirements cannot be deferred for an action that relies on them.
BP05 still **STOPPED** until an explicit subsequent owner instruction. Overall
BP04 is not relabeled PASS and no original limitation criterion is weakened.

### FS-P03-A execution and next action

Owner approved A/20MiB and the PBS architectural direction. The qualification-exit
repair is implemented with a shared explicit case/profile policy, diagnostic
preservation and normal/optimized subprocess regression. Independent review covers
the exact code and local BP04 dependency boundary; see the
[executed report](../reports/bp04-fs-p03-a.md).

Actual installed regression could not start because OS sandbox application was
denied. No retry or execution without isolation. Existing accepted local product
evidence is unchanged; do not call the changed runner freshly product-qualified.
BP05 remains stopped. The next approval request is the
[B execution order](bp04-runtime-package-b.md), whose verifier/isolation prerequisites
are real STOP gates; no runtime was downloaded in A.

## Historical ETAP03 — earlier dependency plan

Historical planning baseline: **PLANNING_ONLY / OWNER_APPROVAL_REQUIRED**. Local ETAP02 product results were
accepted by the owner; full BP04 remains PARTIAL/HOLD. The existing runtime,
pinned source, manifests, checksums and test evidence are preserved. A read-only
recheck of the full8426-file/link runtime and pinned source passed. No runtime
build, component installation, backend change, repair implementation, hosted-CI
run, forced termination, artifact deletion or publication was performed here.

The [eleven-item matrix](../reports/foundation-limitations-matrix.md) records each
initial/final status, cause, impact, categories, proposal, work, tests and remaining
blockers. All eleven stay open. Categories overlap and are scope-specific:

- **Direct BP04 qualification:** L04 native chain, L10 exact SQLite profiles,
  L11 integrity/per-build acceptance, L09 native filesystem/VFS subset; L06 for
  Windows positive state. Accepted bounded local product PASS is retained.
- **Platform qualification:** L01/L02/L03/L04/L06/L09/L10/L11 in the affected
  runtime/OS/filesystem scope. L07/L08 separately constrain backend/client claims.
- **Distribution:** L01/L02/L03/L04/L06/L10 constrain affected advertised platform
  support; L05 constrains bundled native/backend rights. This is not a blanket
  prohibition on the original pure-Python wheel because of excluded vendors.
- **Full Framework qualification:** all eleven limit their corresponding claims;
  zero of87 capabilities is promoted to fully qualified by this plan.
- **Owner decisions:** L01/L03/L04/L05/L06/L07/L08/L09/L10/L11 involve proposed
  support, tool, design, rights or residual reliability decisions. These are never
  security waivers. L02 execution still needs its concrete later package approval.
- **External environments/evidence:** all eleven need the corresponding real
  vendor, OS, hosted runner or native client evidence for complete closure; local
  plans and green jobs with required skips cannot substitute for it.

L07 general Git and L08 actual client delivery are not direct blockers of bounded
metadata-only BP04. Full object backup in L09 is a gate before that capability is
used, distinct from currently passing metadata backup. Scope-specific BP04
acceptance does not require pretending all future Framework features already exist.

### Technical dependency order

Steps R01–R10 are subscopes of existing STAB work, not new capabilities. The table
is a recommended execution queue; only the named prerequisites are hard technical
dependencies. Implement one approved repair at a time, then its tests, regression
and independent review. An unresolved local gate blocks its dependents only.
An R01 prerequisite below means the relevant exact inventory/intake evidence,
not full R01 success or global Apple authentication. R02 rights work and POSIX
R08 design can use the accepted bounded fixture and exact selected input records
even if new verifier execution/Sigstore verification is blocked. A newly executed
native tool or newly built runtime still needs its own admission before use.

| Step | Existing limits/work | Hard prerequisites | Proposed deliverable and qualification gate |
| --- | --- | --- | --- |
| R01 | L04; STAB-06 intake subset, supports STAB-01/07 | Preserved accepted local baseline | FS-P01 authenticated source/provider ledger, verifier bootstrap and negatives; unknown native evidence stays open |
| R02 | L05; STAB-07 | Exact input inventory from R01 for the selected payload | Per-component build-use versus redistribution rights/notices; no universal MIT claim |
| R03 | L01/L10; STAB-05/01 | R01 source/provider intake; relevant R02 build-use clearance before a build | Select per-OS runtime artifacts, available exact branches and provider profiles; separately approve any build/link/provider substitution |
| R04 | L02; STAB-04 | R03 admitted disposable hosted macOS runtime | Execute required existing cache attack and redirect negatives on the actual runner, no mandatory skip |
| R05 | L03; STAB-08 | R03 admitted Windows bootstrap runtime | Bounded pinned diagnostics; causal evidence or explicit scoped reliability residual-risk decision, never security/test waiver |
| R06 | L06; STAB-02 | R03 admitted Windows runtime and separately approved handle design | C02/C03 retained-handle backend and C06 namespace qualification on real Windows/NTFS, race/reparse negatives and full integration |
| R07 | L10/L11 and native subset L04/L09; STAB-01/06 | R03 per profile; R04 for macOS hosted security claim; R05 reliability treatment and R06 for full Windows claim | Exact installed product/native/CI qualification, independent review, zero required skips; forced termination remains blocked unless host authorization genuinely changes |
| R08 | L07; STAB-03 | R01 and selected native/tool intake; R06 only for Windows source support | Bounded packed-Git design, implementation and object-relation/isolation tests; worktrees/alternates/remotes separately scoped |
| R09 | L09; STAB-06 recovery subset | R07 admitted C06/VFS/filesystem profile and separately approved object/recovery design | Full object inventory/manifest, owned copy/publication, corruption/missing-object and checkpoint/hot-journal recovery; metadata-only refusals remain until then |
| R10 | L08; STAB-09 | For planning: accepted BP03 contracts. For implementation: separate BP05 authorization and exact native admission | Native effective-profile/discovery/delivery qualification plan only in this scope; actual reader delivery implementation STOP |

R05 and R06 are independent after R03; their queue order is not a causal dependency.
POSIX R08 can progress without Windows closure. Provider intake in R01 precedes
new profile admission, while final STAB-06 native closure still requires corrected
integrity evidence from STAB-01. This sub-scope split avoids a false dependency
cycle or rebuilding an already accepted local fixture.

R07 includes all52 existing BP04 cases with genuine per-OS applicability, full
BP01–BP03 regression, current wheel build/RECORD/payload/install/uninstall,
native/concurrency/integrity/backup/recovery and reviewed host-boundary negatives.
A Windows backend-denial PASS is not positive Windows state qualification. Keep
the previously denied forced-termination operation BLOCKED; moving or renaming
the same probe to evade denial is not a changed authorization condition. Physical
power loss and unsupported hot-journal repair cannot be inferred from self-exit.
Hosted CI execution on current local changes requires separately approved
publication/dispatch; this plan grants neither.

For R06, [CreateFileW's documented retained handles and reparse flags](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)
are primitives to evaluate, not a proof of ancestor or race safety. The design
must retain directory/file identity, enforce volume/root/reparse constraints,
read through handles, test swap/case/link/cancellation/cleanup cases and separately
admit SQLite's namespace accesses. POSIX descriptors are not a Windows backend.

For R08, [Git cat-file raw batch access](https://git-scm.com/docs/git-cat-file)
is a candidate to compare with the current bounded parser. Explicitly exclude
`--filters`, `--textconv`, hooks, discovery-driven fetch and uncontrolled config,
alternates or ambient paths. Pin executable/native identity and use a closed
environment and bounded process/output lifecycle; verify commit/tree/blob/path
relations rather than trust ref names. No subprocess backend is implemented here.

For R09, approve a complete object/recovery contract before code: content inventory,
hashes/size limits, manifest version, corruption/missing/extra-object refusal,
owned staging and atomic publication, fresh restored instance/epoch, interruption
cleanup and current rights checks. Authority, historical receipts and external
effects must never be replayed as current permission. Real hot-journal repair and
power-loss evidence require their own admitted filesystem/host test conditions.

For R10, plan actual effective profile/session/managed override attestation and
missing/reordered/truncated/changed-page negatives per client. Native instruction
delivery is future implementation: no client/global configuration mutation or
Smart Reader implementation is included in ETAP03.

### SQLite provenance and repeatable runtime alternatives

Current preserved fixture: CPython3.14.11, Apple SQLite3.54.0, default `unix` VFS,
source ID ending `8fa8248e303219400c646a885e36dfc52eae33d83f4412e3f369b2be5373aapl`,
compile-option SHA256
`71d63d9a75885c21c63c7a2cbeab0530690700f9fdb8e31b174fd6a249b2c446`.
Binding/C API identity and local tests are confirmed; shared-cache image
authentication, exact backports and native redistribution rights remain PARTIAL.
Recorded paths and compile strings do not independently authenticate loaded code.
The existing isolated absolute interpreter entrypoint stays in use without rebuild.

New availability research separates downloadable artifacts from admitted providers:

- Official [Python3.12.16](https://www.python.org/downloads/release/python-31216/)
  and [3.13.18](https://www.python.org/downloads/release/python-31318/) releases
  are source-only with no installers. L01 needs a qualified source/vendor
  distribution decision or explicitly narrower supported cells, not an older
  patch downgrade. Nothing was installed or built from these branches.
- The preserved3.14.11 source recipes select SQLite3.50.4 for Windows
  (`PCbuild/python.props`) and the macOS installer builder. This is recipe
  evidence, not independent authentication of shipped installer bytes; historical
  hosted observations also found3.50.4, below the unchanged3.51.3 floor.
- Upstream [SQLite downloads](https://www.sqlite.org/download.html) currently offer
  [3.55.0](https://www.sqlite.org/releaselog/3_55_0.html) source and Windows DLLs.
  Linux/macOS tool archives are CLI programs, not a qualified CPython provider.
  A newer available release is not automatic security/compatibility admission.
  No DLL substitution, SDK patching, system-library replacement or quarantine
  removal is authorized by download availability.

| Runtime variant | macOS / Linux / Windows implications | Repeatability, cost and decision |
| --- | --- | --- |
| Stock interpreter + OS/vendor SQLite | Small/simple for developers; provider versions, patches and loader paths vary. Current local macOS fixture passes; existing hosted builds below floor remain denied. | Preserve current fixture; unsuitable as an unconditional cross-platform native guarantee. Every exact profile needs qualification. |
| Per-OS C09 bundle with pinned CPython and separately pinned upstream SQLite build | Fits existing developer-wheel/future managed-bundle architecture; needs OS/ABI/loader/VFS/filesystem-specific builds, rights, signed delivery and full test suites. Still depends on an explicitly scoped OS substrate. | Recommended future distribution direction for evaluation. More artifact/storage/update work, less accidental ambient library variation. Separate design/build/provider approval before changing current runtime. |
| Qualified third-party standalone Python | Can supply missing cells; native dependencies, source/build correspondence, licenses, update channel and isolation still require independent intake. | Candidate to compare against own builds, not automatically trusted or smaller. No vendor selected or downloaded. |
| Rewrite runtime in another language | Does not itself solve native SQLite/VFS, rights, client or platform evidence gaps. | No measured necessity; preserve accepted architecture and minimal Python runtime dependencies. |

Source authentication, build-use rights, tested binary/loader identity and
redistribution are separate gates on every OS. A deterministic source manifest
alone does not prove bit-for-bit reproducible binaries. Exact build manifests,
artifact hashes and per-profile evidence are required before advertising repeatability.

### Architecture assessment without a redesign

The accepted nine-component local modular monolith, C06 state boundary and C09
delivery owner can accommodate qualified per-OS artifacts. ADR005 already
distinguishes developer wheels from future managed bundles. ADR016's immutable
owned updates and ADR018's rights intake remain the design basis; their existence
does not establish an implemented updater or distribution qualification.

| Owner objective | Current evidence and remaining work |
| --- | --- |
| Simple user installation | Owned wheel install/uninstall works in the accepted fixture. General user runtime acquisition and a complete native bundle remain unqualified. |
| Repeatable environment | Pinned source, build manifest, checksums and recovery instructions preserved. Full native/OS lineage and cross-OS rebuild qualification remain incomplete. |
| Independence from accidental system libraries | Current Apple fixture deliberately uses the system shared-cache provider; it does not satisfy this as a universal distribution claim. Evaluate closed per-OS native inventories through C09. |
| Safe updates | Existing lifecycle ownership is bounded. Complete immutable update/signature/rollback and anti-downgrade qualification are future gates, not delivered here. |
| macOS, Linux and Windows | Current native macOS evidence is bounded; hosted profiles and Windows handles remain explicit blockers. Python syntax portability is insufficient. |
| Low resource use | Current allocated runtime296.5MiB and seven-start median about0.966s are observations, not a cross-version benchmark or proven budget failure. Minimize copies, serialize heavy work and measure each proposed bundle. |
| Minimal dependencies | Product has no new third-party Python runtime dependency. Proposed verifier is a separately admitted maintainer tool; vendor licensing/updates still matter. |
| Development of all87 capabilities | Existing accepted allocations/contracts remain the planning basis. They are not implementation or performance proof for87 capabilities; keep the exact register and evidence axes unchanged. |

No current evidence demonstrates a need to change language, components, C06
backend, SQLite floor or frozen record/port schemas. Any later change must identify
a reproducible gap, compare alternatives and obtain its own scoped approval.

### First package submitted for approval

[FS-P01](bp04-first-stabilization-package.md) is the source/provider provenance
subset of R01. It specifies an isolated, pinned, maintainer-only verifier candidate,
an independent authentication bootstrap gate before execution, exact Sigstore
positive/negative cases, a provider/backport/rights ledger, resource budget,
preservation checks, regression scope and independent review. A failed bootstrap
blocks verifier execution and dependent source verification without installing a
fallback or changing the running product. Independent read-only ledger work can
continue with a PARTIAL result; no whole-package or global native PASS is implied.

Current package execution is NOT_RUN. The requested decision is approval of that
bounded package, including guarded verifier intake; it is not acceptance of native
provider provenance or authorization to change/rebuild the qualified runtime.

### FS-P01 execution update —2026-12-14UTC

The owner approved FS-P01 and200MiB. Its [report](../reports/bp04-fs-p01.md)
supersedes the historical NOT_RUN statements above for that package only.
Preservation, source-digest and wheel/RECORD checks PASS; fresh existing-runtime
provider/411-loaded-image/VFS observations and12 boundary negatives PASS.
Independent verifier bootstrap was not established: no verifier binary downloaded,
crypto positive/negative cases BLOCKED and verifier boundary NOT_RUN. Provider
authentication, backports, rights and all11limits remain open; BP04 PARTIAL/HOLD.
No runtime rebuild/backend/architecture change, product rerun, BP05 or publication.

Next proposal: FS-P02, the R02/FND-L05 exact rights/notices ledger for current
build/runtime components and proposed ready-runtime metadata, separating build-use
and redistribution obligations. This independent work can proceed after its own
approval without declaring R01 crypto PASS. No new installation/build or runtime
selection is included. All other execution steps remain unexecuted proposals.

| Work | Existing limits | First acceptance gate | Blocking scope |
| --- | --- | --- | --- |
| STAB-01 SQLite state integrity and exact-build qualification | FND-L10, FND-L11 | BP04 report and owner acceptance, before BP05 persistence | Full state qualification; independent corrected POSIX core may progress only after owner acceptance |
| STAB-02 Windows safe source handles and project.resolve | FND-L06 | Before Windows BP03/BP04 filesystem qualification or BP05 file-backed integration | Complete Windows filesystem Foundation |
| STAB-03 Real Git object acquisition scope | FND-L07 | Before general Git-backed BP05/MVP use or each added backend claim | Full general Git source acquisition; bounded FILE/loose-object authoring remains possible |
| STAB-04 Required macOS runtime-cache test | FND-L02 | Next macOS Foundation security qualification, before claiming the missing BP01 case | Full macOS Foundation security qualification |
| STAB-05 Unavailable Python distribution cells | FND-L01 | Before macOS/Windows Python3.12 or3.13 support is advertised | Four exact OS/interpreter cells; language compatibility is not binary qualification |
| STAB-06 Native runtime, loader and filesystem boundary | FND-L04, FND-L09 | Before each native client launch or native state/platform admission, including dependent BP05 use | Full native trust/isolation and state qualification |
| STAB-07 Build and runtime license/supply-chain intake | FND-L05 | Before any backend/vendor/runtime redistribution and before release supply-chain acceptance | Redistributed native/backend artifacts; original pure-Python wheel can progress without those payloads |
| STAB-08 Historical Windows DENIED reliability incident | FND-L03 | Windows Foundation reliability review, before a broad support claim | Unresolved causal/reliability scope; disappearance is not a root-cause fix |
| STAB-09 Declared instruction scope versus native delivery/activation | FND-L08 | BP05 declared-page delivery acceptance; before any actual-client completeness or extension execution claim | Native effective-discovery/activation completeness only; inert declared metadata remains a bounded scope |

## STAB-01 — SQLite state integrity and exact-build qualification

Status: IN_PROGRESS. Corrected held-snapshot state path, exact native identity/patch/VFS evidence, explicit NOT_ADMITTED decisions and regression reports.

Platform scope: Unadmitted Linux/macOS SQLite builds; Windows state independently blocked.

Next-package impact: Persistent BP05-BP07 operations on unadmitted builds; all BP05 still owner-stopped.

Required evidence:

- Installed C06 journal switch before own DDL and after validation; held create/backup/verify/restore snapshots.
- Exact public older-build denial; all required state/lifecycle/recovery tests in each admitted scope.
- Native CAS/concurrency, descriptor lifetime, abrupt/forced/committed process exit, backup/restore and cancellation.
- Known-issue/backport and enforceable host-exclusion evidence; no blanket WAL-free claim.

Acceptance: No open code integrity blockers; evidence/report accepted. Older profiles remain denied unless separately qualified and finally admitted.

Rollback: Revert application package only; preserve owned state and unaccepted targets; never replay grants or downgrade schema.

## STAB-02 — Windows safe source handles and project.resolve

Status: NOT_STARTED. Reviewed Win32 handle-based path/reparse/identity backend in existing C02/C03; separate SQLite namespace admission.

Platform scope: Windows source/discovery/state; runtime and inert metadata are separate scopes.

Next-package impact: Windows BP05 reader/context/source integration; native SQLite PASS alone is insufficient.

Required evidence:

- Actual NTFS handle/reparse/junction/symlink/hardlink/case/race and wrong-volume negatives.
- Read bytes through retained handles; no check-then-path-open fallback.
- Cross-project roots, project.resolve, source/discovery/bundle/state and install/uninstall regressions.

Acceptance: All applicable positive/negative cases execute on Windows; separate source-handle and SQLite state boundaries reviewed.

Rollback: Disable unsupported Windows filesystem operations; retain runtime/metadata behavior and user files.

## STAB-03 — Real Git object acquisition scope

Status: NOT_STARTED. Qualify an existing C03 backend for bounded packed SHA1/SHA256 repositories; explicitly separate worktree/alternate/remote scope.

Platform scope: Every platform claiming packed/worktree Git sources.

Next-package impact: Default reader workflows against common packed repositories.

Required evidence:

- Actual packed repositories, immutable commit/path/blob/content relation and changed-ref negatives.
- Malformed/truncated/delta/object-size/resource limits, hooks/filters/config/fetch not implicitly executed.
- Trusted pinned Git subprocess versus independent parser tradeoff reviewed before implementation; no new module or copied code by assumption.

Acceptance: Exact backend/support table and all relevant identity/security tests accepted; unsupported backends still fail closed.

Rollback: Restore bounded loose-object backend; no repo mutation, hooks or fetch.

## STAB-04 — Required macOS runtime-cache test

Status: NOT_STARTED. Disposable admitted runtime on the actual hosted macOS runner and real cache-canary execution attempt.

Platform scope: Hosted macOS required-cache fixture.

Next-package impact: Any macOS security claim relying on the missing cache/redirect negative.

Required evidence:

- Relocation/source-build or separately qualified disposable runtime provenance; original SDK remains untouched.
- Required stale/valid pyc canary and inherited redirect negatives; prove canary code did not execute.
- No replacement of a mandatory skip by N/A or job SUCCESS.

Acceptance: Required existing case executes and passes on the claimed runner; local custom-runtime PASS is separate evidence.

Rollback: Remove only unchanged owned test app/runtime; retain historical skipped evidence.

## STAB-05 — Unavailable Python distribution cells

Status: NOT_STARTED. Pinned available vendor assets or a separately approved source-build distribution plan; no older patch fallback.

Platform scope: macOS3.12/3.13; Windows3.12/3.13.

Next-package impact: Those cells only; tested Linux and3.14 scopes can progress independently.

Required evidence:

- Official artifact availability/digests/source origin and current branch security support.
- Full applicable installed product/negative/lifecycle suite per newly available cell.
- If no artifact exists, report BLOCKED and decide distribution/support scope before a release.

Acceptance: Each claimed cell has actual qualified artifacts/tests; otherwise preserve an explicit unsupported cell.

Rollback: Retract only the affected support claim; do not install an older insecure interpreter.

## STAB-06 — Native runtime, loader and filesystem boundary

Status: NOT_STARTED. Exact interpreter/native dependencies/import roots/provider identity, enforced host boundary and supported local filesystem scope.

Platform scope: Any unqualified runtime/native loader/VFS/filesystem.

Next-package impact: Native launch and state persistence outside the admitted offline fixture.

Required evidence:

- Authenticity/source/build/loader inventory; hashes alone do not authenticate a vendor.
- Actual enforced readonly/isolation, environment/import/cache/escape and hostile swap negatives.
- Default VFS/provider identity, locking/sync/recovery and namespace-writer exclusion; Markdown is not isolation.

Acceptance: Explicit admission per claimed environment and action; unknown native scope remains denied.

Rollback: Revoke affected environment admission; preserve state/history and usable independent diagnostics.

## STAB-07 — Build and runtime license/supply-chain intake

Status: IN_PROGRESS. Owner-approved [FS-P02](../reports/bp04-fs-p02.md) completed
bounded retained-artifact accounting and draft notices/SBOM, with exact source/
rights attribution still PARTIAL. Original MIT scope remains separate. FS-P03
export-manifest/per-file mapping proposal was rejected and superseded by FS-P03 below; no architecture,
runtime mutation, binary installation or redistribution is authorized.

Platform scope: Every bundled or redistributed runtime/backend.

Next-package impact: Bundle distribution and external-code reuse; original source implementation remains independent.

Required evidence:

- Inspect actual setuptools vendors and proposed native/runtime transitive inputs.
- Verify product wheel excludes backend/vendors/native runtime.
- Resolve attribution/redistribution and update/signature provenance before shipping any bundle.

Acceptance: Relevant rights and notices accepted for the exact distributed payload; no blanket MIT clearance.

Rollback: Do not distribute unresolved inputs; retain original wheel/source and truthful build-only limits.

## STAB-08 — Historical Windows DENIED reliability incident

Status: NOT_STARTED. Pinned repeated trials and causal diagnostic evidence, or explicit owner-reviewed residual-risk treatment.

Platform scope: Windows initial DENIED incident.

Next-package impact: Any Windows reliability assertion that would close the original incident.

Required evidence:

- Repeat the exact original path under recorded runtime/build inputs and bounded redacted diagnostics.
- Distinguish causal reproduction/fix from later PASS observations.
- Keep original UNKNOWN cause if evidence cannot establish it.

Acceptance: Causal evidence or explicit scoped risk acceptance; never relabel UNKNOWN as fixed.

Rollback: Keep incident open and narrow support claims; no security bypass.

## STAB-09 — Declared instruction scope versus native delivery/activation

Status: NOT_STARTED. Separate declared transport evidence from actual client discovery/delivery/application; current rights and execution admission only where implemented.

Platform scope: Each unqualified AI client/profile/managed override.

Next-package impact: Native Smart Reader delivery/receipt claims and later skill/agent activation.

Required evidence:

- Missing/truncated/reordered/changed pages and exact locators; hash is not delivery.
- Actual effective profile/session/managed override parameters before completeness; no config-only attestation.
- Native rights/ownership/isolation before activation; no global ECC/Codex mutation.

Acceptance: Accept only tested declared/native scopes; future activation remains planned until its own tests.

Rollback: Invalidate affected delivery/trust receipts; keep source and historical evidence, no global uninstall.

## Persistent gates

FND-L09 metadata-only backup stays enforced. Full retained objects/hot-journal repair require separate tests before any dependent feature uses them, not automatic BP08 closure.

BP08 integrates earlier accepted evidence; it does not retroactively close skipped
tests, absent interpreters, unsafe path handling or unknown licenses. The overall
Foundation/platform status remains PARTIAL until each applicable criterion has
evidence. Independently authored POSIX work does not grant support to blocked cells.

[Machine plan](foundation-stabilization.json) · [durable limits](../reports/foundation-limitations.json) ·
[SQ-COMPAT-01](../development/sqlite-compatibility.md)
