# BP04 FS-P02 — component rights and notices

**PARTIAL. FND-L05 remains OPEN/PARTIAL; overall BP04 remains PARTIAL/HOLD.**
Owner authorized a component/license/SBOM/notices audit only. No binary was
installed, no runtime rebuilt or changed, no architecture selected, no blocked
crypto check retried, no publication/BP05/PR11 merge occurred. Source checkpoint:
`8ba2b0f76103fb321601bfc5423da8a9778a0829`; current0.1.0a4 wheel and accepted local
ETAP02 evidence remain separate from this documentation/accounting package.

## Deliverables and completeness

- [Component register CSV](../legal/fs-p02-components.csv): name, exact observed
  version or UNKNOWN, provenance, roles, declared license, redistribution status,
  obligations, notice references, source availability, evidence and qualification.
- [Detailed register JSON](../legal/fs-p02-components.json): same components plus
  artifact-member digests, relationships and explicit completeness limits.
- [SPDX2.3 JSON SBOM](../legal/fs-p02-sbom.spdx.json):547 identified components,
  explicit relationships, NOASSERTION conclusions where unresolved. It describes
  a development/runtime/host/candidate snapshot, not one distributable package.
- [Draft THIRD_PARTY_NOTICES](../../THIRD_PARTY_NOTICES.md) and
  [exact-text appendix](../legal/fs-p02-license-texts.txt):37 unique retained notice
  texts, with exact source locators and digest mapping. This is a draft with
  release gates, not a legal-completeness or redistribution PASS.

Bounded enumeration covers all8426 retained runtime files/links,31 current product
wheel entries, and872 entries in four nested wheels. Every one of these9329
members is mapped. The backend wheel is also a byte-identical retained CPython
test wheel, so it has both build and test-payload roles. Its348 members are not
double-counted as a new artifact. The native inventory covers73 owned Mach-O
outputs. Prior FS-P01 measured411 loaded images:22 owned outputs and389 external
OS images, reconciled separately. FS-P02 does not rerun that native observation.

**Enumeration PASS is not license-attribution PASS.** CPython's acknowledgment
list explicitly calls itself incomplete. Base-license mapping does not resolve
every inline license, embedded object, retained test-data file or future vendor
payload. Unknown versions are not inferred from an OS build number. Register
rows have individual status/notes; the whole runtime/backend and unseen future
distributions remain NOT_CLEARED. The unknown toolchain-child/source inventory is
also explicit rather than replaced by a fabricated list of programs.

## Findings by distribution role

| Scope | Current evidence and rights assessment |
| --- | --- |
| Framework wheel/original code | MIT; exact LICENSE in wheel, no declared third-party Python runtime dependency,26 application payloads previously matched current source. Root license retained. This is original-code scope, not full runtime or repository-reference relicensing. |
| Build-only setuptools84.2.1 | Exact cached artifact SHA256 `ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2`;12 vendor METADATA records plus two NOTICE-only copied/generated-code owners. Top-level MIT does not override them. |
| Runtime-contained inactive pip26.3 | Source archive retained the wheel despite `--without-ensurepip`. Its18 pinned vendors include certifi MPL, idna/Pygments BSD, packaging dual Apache/BSD and other MIT/Apache/ISC/PSF material. No pip installation/import is claimed. |
| Runtime test payloads | setuptools archive plus example21.12/example2=1.0.0; examples have no embedded LICENSE. Retention in a future full-runtime export brings a rights question even if tests are never executed. |
| CPython3.14.11 | PSF/historical notices plus incorporated software. Expat2.11.0, libmpdec2.5.1, Unicode16.0.0 and HACL source revision observed in retained source. KaRaMeL header terms and exact compiled/retained mapping remain incomplete. |
| OS-provided/loaded images |389 external host images, recorded by path and LC_UUID from FS-P01. Their individual semantic versions/terms are not inferred; none is declared bundled. Current SQLite vendor3.54.0/source/options identity is separate from rights to redistribute its Apple/SEE image. |
| Toolchain | Retained clang21.0.0/clang-2100.4.1.1 and SDK26.5 digests; current Xcode27.2/27B51 markerEA2002 and Make3.81 observations are not proof of all historical executed child tools or applicable accepted terms. SDK/toolchain binaries are not copied into the product wheel. |
| Configured hosted CI | Three immutable action pins, PyYAML6.0.2 and an explicit unresolved runner/action transitive substrate; these are configured build/test inputs, not current product dependencies or new executions. |
| Maintainer/test tools | Existing host Python3.14.6/GitHub CLI2.97.0 are separate from product runtime. Optional dependency extras in METADATA are not falsely listed as installed. Cosign remains an uninstalled candidate, with crypto BLOCKED. |
| Future runtime bundles | Three exact3.14.11+20261211 candidate assets known from FS-P01 metadata. Binary contents/transitive versions/licenses/source offers and notices NOT_RUN; no blanket license or support clearance. |

The register's qualifiers distinguish present payload from installed distribution,
loaded code from retained unused archives, and a declared license from a concluded
right. A component can have multiple roles; actual artifact identity establishes
overlap. The original product wheel is the only currently inspected Framework
delivery payload; no native bundle is produced or advertised here.

## License obligations and compatibility

The retained exact source/archives, not a license-name guess, are the main evidence.
The [Python license documentation](https://docs.python.org/3.14/license.html)
distinguishes PSF/historical terms from incorporated software. Preserve the
relevant copyright/permission/disclaimer texts and Python change summary.
Permissive terms generally do not require publication of the separate original
Framework source, but they still impose attribution or other conditions.

Setuptools' exact NOTICE identifies MPL-covered schemas/validation code and
BSD-covered fastjsonschema material without exact upstream versions. Autocommand's
retained LGPLv3 text incorporates GPLv3; its exact grant and source/conveying
mechanism, required texts and any combined-work duties remain unresolved.
[MPL2.0](https://www.mozilla.org/en-US/MPL/2.0/) requires treatment of the covered
Source Code Form and notices; that must not be generalized into a whole-project
MIT conflict or automatic clearance. Existing build-use acceptance remains
distinct from backend or full-runtime redistribution.

Upstream [SQLite core public-domain rights](https://www.sqlite.org/copyright.html)
do not apply automatically to Apple/SEE material. No Apple image copying is
authorized. The [Apple SDK agreement](https://www.apple.com/legal/sla/docs/xcode.pdf)
distinguishes permitted development use, distribution restrictions and third-party
terms; a current web copy and installed license marker do not prove the exact
agreement applying to every retained build input. This package does not accept
contracts or change SDK/OS access.

The root [MIT LICENSE](../../LICENSE) remains unchanged. Public repository research
source-license references keep their existing MIT/Apache notices. The SPDX
`dataLicense: CC0-1.0` covers original factual SBOM metadata as specified by the
[SPDX format](https://spdx.github.io/spdx-spec/v2.3.1/), not the Framework or third-party
texts. No inbound dependency/source/license conclusion is authenticated by this
formatting choice, SHA, green checker or AI review.

## Future distribution variants

The end user must receive an installer/managed payload: no user-side CPython build
or manual SQLite conflict resolution. All variants require an exact platform/
architecture manifest, source/native identity, rights/notices, safe updates and
actual product/security qualification. No architecture decision is made here.

| Variant | License advantages and unresolved conditions | Delivery consequence |
| --- | --- | --- |
| CPython with system SQLite/libraries | Avoids copying OS images; still owes notices for shipped CPython/embedded code. Actual OS/API terms, vendor patch history and support cells remain scoped. | Installer can check exact admitted host profile; ambient libraries prevent an unconditional repeatability claim. |
| Pinned CPython with own upstream SQLite | Upstream core rights are simpler to trace. Requires complete embedded/native notices and source obligations; optional SSL/libffi/zlib/CRT/libc and build inputs remain separate. | Maintainers build/sign/qualify per OS; users install artifacts. No compiler is required from users. |
| Qualified ready runtime | Can reduce maintainer build work, not licensing/intake responsibility. Build-project MPL2 is distinct from generated payload licenses. Exact full-build metadata must correspond to install-only archive and source offers. | Installer consumes only admitted, immutable artifacts. No candidate has yet met these gates; compressed size/PGO metadata are not qualification. |

Linux glibc/musl/static-link and Windows CRT/UCRT redistribution requirements must
be evaluated for the actual selected versions and delivery form. This package
does not guess them or select a future version. Current partial source/runtime
evidence supports further evaluation within C09; it does not justify a rewrite,
new backend, relaxed SQLite floor or extra product dependency.

## Checks, limits and next approval

`python3 -B tools/check_component_inventory.py --self-test` checks bounded
accounting, unique IDs/member paths, required evidence/status fields, exact notice
digests, graph/package references and external-OS scope. Six in-memory negative
cases reject dropped members, duplicate IDs, missing notice references, falsely
bundled OS images missing SBOM packages and reversed relation direction. Checks use explicit exceptions, including under `python3 -O -B`; optimization cannot disable the gates. These are data checks, not legal or
functional certification; artifacts and vendors are never installed or executed.

Full SPDX JSON Schema validation is NOT_RUN because no admitted installed
JSON-Schema validator is available. The pinned standard schema was read for
required fields and relationship enums; the standard-library checker validates
only its documented subset. General repository-validation also remains NOT_RUN
locally because PyYAML is absent. No dependency is installed to turn either green.
Appropriate JSON/AST/link/privacy/whitespace and existing documentation/security
payload checks are recorded with exact scope in local evidence.

The product/runtime code and accepted ETAP02 artifacts remain unchanged. No
product regression or native stress suite is repeated for this audit. Preserve
FND-L05 and all11limitations; [updated matrix](foundation-limitations-matrix.md).
The87-ID register and all four evidence axes remain unchanged; per-phase counts
and percentages are reproduced in the machine report, with zero fully qualified
capabilities. No cleanup or additional full repository/runtime copy occurs.

Independent separate-agent read-only review: **PASS in the bounded code/data/
evidence/documentation scope**, with no remaining actionable finding after three
corrections. The reviewer checked the archive/member and notice mappings, CSV/JSON/
SPDX relations, optimized validation semantics, retained ETAP02 artifacts and
unchanged87-ID summary. Exact reviewed fingerprints/resolutions are retained with
local evidence. The reviewer did not execute vendors/product/native/crypto tests;
this result is not legal-completeness clearance, human GitHub approval, native
platform admission, owner acceptance or distribution authorization.

Recommended next approval package: **FS-P03 — proposed runtime export manifest and
remaining per-file notice/source mapping**. Define the exact candidate file set,
including an explicit decision about inactive pip/test payloads; finish mapping
HACL/KaRaMeL, incorporated/test data and required source/notice material to it.
Validate the manifest against retained inputs and reject unaccounted files.
No deletion or modification of the working runtime, binary installation, rebuild,
architecture selection or blocked crypto retry is included. This creates a
reviewable distribution scope before a later separately authorized build/intake.
