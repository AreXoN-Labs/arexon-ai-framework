# BP04 FS-P01 — source and native-provider provenance

**PARTIAL — permitted evidence work executed; cryptographic source verification
BLOCKED. Overall BP04 remains PARTIAL/HOLD.** Owner authorized FS-P01 with a200MiB
budget. Local ETAP02 product PASS is retained; no limitation is closed, no new
platform or runtime distribution is admitted. Source checkpoint remains
`8ba2b0f76103fb321601bfc5423da8a9778a0829`; results also identify the exact retained
uncommitted source/wheel. Observation date:2026-12-14UTC.

## Results and acceptance scope

| Requirement | Current FS-P01 result | Remaining gate |
| --- | --- | --- |
| Preserve runtime/source/build/test evidence | PASS: all8426 file/link identities and exact path set; pinned source matches official published SHA256 | Hashes establish retained integrity, not publisher authentication |
| Verify source provenance | PARTIAL: official release/source URL, digest, signing identity and license lineage recorded | Sigstore signature not verified |
| Independently authenticate verifier before download | BLOCKED: no admitted bootstrap route established locally | Authenticated maintained verifier/TUF chain; a same-release key/checksum or self-verification is insufficient |
| Download/install/execute verifier | NOT_RUN under the bootstrap gate | No Cosign binary, fallback environment or new tool installed |
| Crypto positive and five negative categories | BLOCKED: exact source, changed payload, wrong identity/issuer, changed/truncated bundle and invalid trust material | No verifier means no executed crypto case; these are not PASS or omitted mandatory successes |
| Verifier filesystem/cache/network boundary tests | NOT_RUN: no admitted verifier executes | Separate enforced boundary before any future crypto execution |
| Retained runtime boundary | PASS:12 parent/child negatives, isolated/no-site/no-bytecode environment | Existing-runtime scope only; not verifier or cross-UID/root-compromise qualification |
| SQLite identity/VFS/options/loaded-image observation | PASS in the current bounded process | Native authentication, patch correspondence and filesystem/platform admission remain PARTIAL |
| Retained wheel | PASS:69679bytes,26 current source payloads equal,30 non-self RECORD entries verify | No rebuilt or newly installed artifact claimed |
| Product regression | Accepted ETAP02 evidence retained; not rerun for provenance-only work | FS-P01 changed no product/owned-runtime/native input; system-provider byte authentication remains PARTIAL |
| Architecture | Comparison completed; no decision or implementation change | Exact candidate intake, rights, updates and actual per-OS qualification |

The [machine report](bp04-fs-p01.json), [limitation matrix](foundation-limitations-matrix.md)
and [continuity checkpoint](bp04-checkpoint.md) distinguish current observations,
accepted ETAP02 execution and historical hosted results. Raw commands, policy and
probe hashes, complete411-image inventory, source receipts and artifact checks
are retained as ignored local evidence. No private machine paths are required by
the public project.

## CPython source and verifier bootstrap

The preserved source has24249692bytes and SHA256
`700b6544c39dab58dcde2d9358e77a3408995aa1bf9fa6eb51105432fe4e6335`,
matching the current [official3.14.11 release page](https://www.python.org/downloads/release/python-31411/).
The [official signing policy](https://www.python.org/downloads/metadata/sigstore/)
requires Sigstore for3.14; expected identity is `hugo@python.org`, issuer
`https://github.com/login/oauth`. The release page links the source's `.sigstore`
attachment; the connected reader could not retrieve that attachment. No signature
verification or signature-bundle byte checksum is claimed. No alternate channel
was used to evade an access restriction.

The proposed [Cosign3.1.6](https://github.com/sigstore/cosign/releases/tag/v3.1.6)
Darwin arm64 metadata still identifies99904258bytes and SHA256
`0ce6045c42e9f21427b3a8b70d54b130ca35cdd88a38358cc303fc6fec7366ba`.
Published release metadata is not independent executable authentication; the binary
was **not downloaded**. Available metadata includes the KMS bundle, identity bundle,
SBOM and release public key, whose availability does not authenticate their trust root.

The maintained [Cosign bootstrap procedure](https://docs.sigstore.dev/cosign/system_config/installation/)
uses an authenticated TUF key chain and artifact key before OpenSSL verification,
then verifies bundle/log evidence. No admitted existing `cosign`, `sigstore`,
`tuf-client` or `slsa-verifier` was identified in PATH or the bounded user/local
bin search. No maintained TUF client/authenticated artifact key was established.
Using the key from the unverified release would leave the independent trust gap.

Existing GitHub CLI2.97.0 reports ad-hoc signing without a publisher team identity.
Its use for ordinary repository reads is distinct from admitting it as a
cryptographic trust root. The [attestation verifier documentation](https://cli.github.com/manual/gh_attestation_verify)
accepts local artifact or OCI input; an applicable authenticated pre-download
route meeting this package's gate was not established. This is not a claim that
no possible GitHub attestation route exists. No new TUF/Python/Go tool stack,
manual replacement cryptographic implementation or insecure verification flag was
used. Crypto remains BLOCKED; independent permitted ledger work continued.

## SQLite provider, loader and VFS

The existing isolated3.14.11 interpreter was observed under the retained reviewed
read-only/no-network policy and a fresh environment, without importing site or
Homebrew paths. Only an in-memory SQLite connection was used; no product database,
alternative provider, live backup, journal change or library replacement occurred.

| Identity | Observed value |
| --- | --- |
| Host | macOS27.0.1, build26A434, arm64 |
| Binding and C API | Both3.54.0; source identity matches |
| Source ID | `2026-04-09 12:25:13 8fa8248e303219400c646a885e36dfc52eae33d83f4412e3f369b2be5373aapl` |
| Binding SHA256 | `91f7c994271cba752898c58f260e6821dfcfb6be704ed845c0c2a241a0fab446` |
| Sorted compact-JSON compile-option SHA256 | `71d63d9a75885c21c63c7a2cbeab0530690700f9fdb8e31b174fd6a249b2c446` |
| Actual symbol provider | `sqlite3_sourceid`, `sqlite3_libversion`, `sqlite3_vfs_find` resolve through `dladdr` to `/usr/lib/libsqlite3.dylib` |
| Observed provider LC_UUID | `73d616f2-7b6c-3046-8de6-656f74793d5f` |
| Loader API origin | `_dyld_image_count` resolves to `/usr/lib/system/libdyld.dylib` |
| Loaded-image observation |411 actual process images; all in owned runtime or system roots; no Homebrew image |
| Default VFS | `unix`, API version3; registered names also include memdb, memvfs and unix variants |
| Provider byte digest/authentication | No independently readable dylib image digest; shared-cache image not extracted; authentication NOT_QUALIFIED |

Names and in-process LC_UUID values improve the former73-image **static** dependency
inventory with an actual loaded-image observation. Neither is code-signature,
loaded-memory digest, sealed-OS verification or vendor-source authentication.
Registered VFS availability does not admit NFS/AFP, arbitrary URI overrides,
other filesystems or hostile namespace writers. No VFS was registered or selected.

## Backports, security reachability and licenses

The current vendor source ID differs from upstream
[SQLite3.54.0](https://www.sqlite.org/releaselog/3_54_0.html), whose release/source
identity is dated2026-10-09. No exact Apple-to-upstream source/patch correspondence
was established. Two guessed public Apple repository locations returned404; this
does not prove source is unavailable everywhere. An Apple security announcement
for another OS release cannot authenticate this loaded image's patch set.

The following is a scoped review against the
[upstream issue table](https://www.sqlite.org/cves.html), not an exhaustive security
certificate. Vendor backports for every row remain UNKNOWN:

| Issue family | C06 exposure assessment from existing source | Current disposition |
| --- | --- | --- |
| CVE-2026-119371/119376/119591: crafted SQL or database views | Fixed application SQL; recursive SQL exists. Restore opens a separately admitted owned backup SQLite file before complete semantic validation. | No arbitrary caller SQL; hostile-file/native parser boundary still requires proof |
| CVE-2026-119372/119373/119374 and11822/11824: FTS | FTS options present in vendor build; no C06 FTS tables or queries | Unused in intended schema does not authenticate patches |
| CVE-2026-119377: authorizer/joins | C06 authorizer restrictions and fixed queries remain | No blanket authorizer safety inference |
| CVE-2026-119378/119379: R-Tree/session | Compiled features present, no C06 R-Tree/session API use | Backports unknown; no exploit execution in FS-P01 |
| CVE-2026-119375 and WAL-reset | Owned C06 flows enforce DELETE/FULL and deny WAL switching; hostile external namespace is a separate boundary | No host-wide WAL exclusion or patch claim |

Upstream [WAL-reset documentation](https://www.sqlite.org/wal.html) identifies the
fix at3.51.3 and specific older backports. The existing project floor stays3.51.3;
passing it numerically does not establish Apple's exact patch history. No floor,
PRAGMA, schema, authorizer or backend was weakened. Existing backup intake and
namespace refusals remain active; malformed-database exploit probes are not part
of this package.

License accounting remains scoped:

- Original Framework/wheel code stays MIT. Current wheel excludes build backend
  vendors and the native runtime; these are different redistribution subjects.
- Preserved CPython LICENSE SHA256 is
  `b0e25a78cffb43f4d92de8b61ccfa1f1f98ecbc22330b54b5251e7b6ba010231`.
  PSF/historical notices are retained; this does not clear native dependencies.
- Upstream [SQLite core is public domain](https://www.sqlite.org/copyright.html).
  Vendor options include `CODEC=see-cccrypt`, `CCCRYPT256` and
  `HAS_CODEC_RESTRICTED`. [SEE has separate licensed terms](https://www.sqlite.org/see/doc/trunk/www/readme.wiki).
  Flags identify a rights question; they do not prove a specific license grant,
  its applicability or permission to redistribute Apple's image. No Apple dylib
  redistribution is cleared. [Apple's license page](https://www.apple.com/legal/sla/)
  also distinguishes applicable shipped terms from current web copies.
- Cosign's pinned source is Apache2.0; unexecuted binary/transitive SBOM rights are
  not blanket-cleared. The ready-bundle project's
  [20261211 build-system license](https://github.com/astral-sh/python-build-standalone/blob/20261211/LICENSE)
  is MPL2.0; this is distinct from licenses of its generated CPython/native payloads.
  Those bundles need exact component/notices review rather than inheriting the
  Framework's MIT label. Retrieved reference documents and license remain in
  ignored research evidence; no vendor source is added to the product.

Repeatability is therefore bounded: the retained source/build/output manifests and
runtime hashes reproduce an identifiable local fixture, but do not freeze the
OS's shared-cache provider across host updates or prove bit-identical rebuilding.

## Runtime alternatives for ordinary users

The target user must receive an installer/managed artifact and must **not** compile
Python or resolve SQLite conflicts. This requirement is recorded without selecting
or changing architecture. Existing C09/ADR005 can host qualified per-OS delivery;
no alternate C06 backend, language, schema or port is introduced.

| Criterion | System-library runtime | Pinned runtime with own SQLite | Independently qualified ready runtime bundle |
| --- | --- | --- | --- |
| Security | OS/vendor updates help; exact patch and loader identity vary with host | Explicit version/options/loader scope; Framework owns timely native security updates | Vendor build/update chain must be authenticated and checked independently; vendor maintenance is not automatic admission |
| Repeatability | Exact local fixture possible, ambient provider changes remain | Strongest control of shipped inputs/artifacts; OS/ABI substrate still scoped | Exact artifact pins can be repeatable after full intake; moving latest tags cannot |
| User installation | Developer wheel needs a separately admitted runtime; unsuitable as the only beginner path | Per-OS installer/owned managed bundle hides build/conflict work | Per-OS installer can consume admitted archives; user never compiles |
| Size | Current retained runtime296.5MiB allocated; shared OS bytes not bundled | NOT_MEASURED; depends on selected extensions, symbols and static/dynamic packaging | Observed compressed candidates below; expanded/peak/update footprint NOT_MEASURED |
| Performance | Historical ETAP02 seven-start median about0.966s, not a comparative benchmark | NOT_MEASURED; pinning does not imply faster startup/queries | NOT_MEASURED; vendor PGO/LTO labels are not Framework benchmarks |
| Licenses | CPython plus actual OS/vendor terms; Apple SEE/native rights unresolved | Exact CPython/native build/notices ledger; core SQLite public-domain status does not clear every component | Full transitive notices and binary/source correspondence; audit optional DBM/readline/SSL dependencies |
| Maintenance | Lower bundle-build work, higher ambient compatibility/support variation | Highest build/sign/update/CI responsibility across all three OS families | Less build work, continued intake/signature/CVE/compatibility and update/rollback responsibility |

Availability-only candidates from
[python-build-standalone20261211](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211):

| CPython3.14.11 GIL-enabled install-only stripped target | Compressed bytes | Qualification |
| --- | ---: | --- |
| macOS arm64 |24114347| Metadata observed; not downloaded or admitted |
| Linux x86_64 glibc |32761523| Metadata observed; not downloaded or admitted |
| Windows x86_64 MSVC |23769276| Metadata observed; not downloaded or admitted |

The [distribution documentation](https://github.com/astral-sh/python-build-standalone/blob/main/docs/distributions.rst)
distinguishes full archives with `PYTHON.json`/build information from install-only
archives that omit them; stripped archives also omit debug symbols. Intake must
correlate full build metadata/licenses with the exact install artifact.
[Technical notes](https://github.com/astral-sh/python-build-standalone/blob/main/docs/technotes.rst)
describe native dependencies and differing link choices, including SQLite within
`_sqlite3`. Neither these notes nor an asset name confirms the exact SQLite version,
patch set or binary contents of the selected release. No ready bundle has yet
passed Framework qualification. Concrete candidate digests and pinned source-blob
references are retained in the machine/local evidence. Other architectures,
glibc/musl, optional extensions and Windows safe handles remain separate gates.

Recommendation for evaluation: compare managed per-OS own builds against admitted
ready bundles; retain the working system-linked fixture for current research.
No selection, bundle installation, relinking or architecture change is made here.

## Reproducibility, storage, review and next package

Source verification can be resumed only after independently admitting the verifier
and its trust chain. Preserve exact URLs/digests, signer/issuer, authenticated roots,
transparency/signing-time evidence and positive/negative output. Follow the guarded
[FS-P01 procedure](../planning/bp04-first-stabilization-package.md); never make
the unverified candidate its own initial root of trust.

Provider observation reuses the retained native identity helper and reviewed
runtime policy. Its private diagnostic source and policy hashes, fresh environment,
complete output, command and12 boundary cases are retained. The helper observes
only existing dependency handles and does not run its native stress suite.
All accepted ETAP02 results remain historical execution evidence, separately
identified by the unchanged wheel digest; current preservation is fresh evidence.

No verifier/runtime archive/environment/full repository copy was created. New
evidence is small text/JSON plus one diagnostic script staged in the already-owned
workspace; exact allocated bytes and the before/after free-space observations are
recorded in the machine report. The200MiB cap applies to all FS-P01-created artifacts;
prior runtime/build assets are preserved, not reclassified as new package cost.
Retain evidence/manifests with evidence hold; no TTL, deletion or unrelated cleanup.

The87-ID register and its four evidence axes are preserved. Implementation and
functional-qualification counts/percentages for all phases are reproduced in the
machine report from the unchanged canonical register; zero capabilities become
fully qualified. Structural checks are not behavior or benchmark certification.
Full repository-validation workflow remains NOT_RUN locally because PyYAML is
absent; no dependency was installed. No hosted CI or publication was performed.

Independent separate-agent read-only review: **PASS in the bounded FS-P01 scope**,
with no remaining actionable finding after recorded corrections. It covered the
public reports/plan/matrix, retained diagnostic/helper/policy chain, raw-to-public
projection, protected ETAP02 artifacts and unchanged87-ID summary. Exact reviewed
fingerprints and resolutions are retained with local evidence. The reviewer did
not rerun probes/product/native/crypto tests or authenticate Apple image bytes,
backports or platform support. This is not a human GitHub approval or owner
acceptance of the partial result.

Recommended next approval package: **FS-P02 — exact build/runtime rights and
notices ledger (FND-L05 / R02)**. Audit the existing backend/vendors, CPython/native
inputs and the proposed ready-bundle component metadata; separate build-use from
redistribution, enumerate required notices/source obligations and unresolved rights.
Deliver exact payload manifests, per-component decisions and independent review.
No new binary installation, product/runtime rebuild, provider substitution, bundle
distribution or architecture decision is included. This independent work can
progress while the crypto bootstrap remains BLOCKED; a future signature attempt
requires genuinely new admitted trust evidence, not repetition of this blocked step.
