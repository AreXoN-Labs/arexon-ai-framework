# Third-party notices — FS-P02 draft

**DRAFT / PARTIAL. This document does not clear a runtime/backend bundle for
redistribution and does not change the Framework's MIT license.** It distinguishes
the existing original wheel, public research references, retained development
runtime and possible future distributions. No new release or payload is built.

The original AreXoN AI Framework0.1.0a4 wheel contains26 original application
payloads and its metadata; its [MIT LICENSE](LICENSE) is included in the wheel.
It does not contain CPython, SQLite, setuptools, pip or OS libraries. Public
repository third-party reference material retains its existing
[ECC notice](docs/research/ecc-v2.2.3/NOTICE.md) and source-license files. MIT covers
original project contributions; it does not relicense third-party legal texts,
referenced projects or native/vendor artifacts. Factual SPDX metadata expressly
uses the standard's CC0 data-license field; that field does not cover this notice,
the product code or reproduced third-party license texts.

## Conditional notices for a future runtime/backend distribution

The [component register](docs/legal/fs-p02-components.csv),
[detailed inventory](docs/legal/fs-p02-components.json) and
[SPDX snapshot](docs/legal/fs-p02-sbom.spdx.json) identify exact observed versions,
artifact identities, roles, obligations, source-availability requirements and gaps.
SHA256 notice references resolve into the
[retained exact-text appendix](docs/legal/fs-p02-license-texts.txt). The appendix
preserves original text; repeated texts are deduplicated by exact UTF-8 digest.
It contains conditional material beyond the current wheel, and is not a minimal
or legally complete release-specific notice bundle.

| Component/scope | Applicable notice and source treatment before shipping |
| --- | --- |
| CPython3.14.11 | Retain PSF/historical agreements and copyright, summarize Python modifications and map incorporated software separately. Root LICENSE alone is insufficient for all stdlib/test/native material. |
| Embedded Expat2.11.0 / libmpdec2.5.1 | Preserve MIT/BSD notices from exact sources; confirm source/object correspondence in the selected build. |
| HACL* pinned source and KaRaMeL support | Retain HACL MIT copyrights; separately resolve Apache/MIT support-header wording and full required attribution/source mapping. |
| Other CPython incorporated code/data | Preserve applicable Mersenne/WIDE, SipHash/dtoa/cfuhash, Unicode, asyncio/GUS and retained test-data notices; incomplete upstream acknowledgment lists do not close per-file attribution. |
| Inactive pip26.3 archive | Its18 vendored components keep their licenses. Preserve MIT/Apache/BSD/ISC/PSF notices; certifi's MPL-covered certificate/source material requires the corresponding MPL treatment. |
| setuptools84.2.1 build input and identical retained test wheel | Preserve12 vendor notices plus MPL validate-pyproject and BSD fastjsonschema copied/generated material. Original product wheel excludes this code. |
| autocommand2.2.2 inside setuptools | LGPLv3-family: establish exact grant and source/conveying mechanism; include required LGPL/GPL texts and assess replacement/relinking/installation duties where applicable. No blanket redistribution clearance. |
| example21.12 / example2=1.0.0 test wheels | Embedded license texts/lineage unresolved. A metadata string does not replace a license grant or required notice. Future inclusion is held. |
| SQLite upstream core | Upstream public-domain dedication covers that core, not Apple's image, SEE codec, unrelated native components or build scripts. |
| Apple SQLite/system images | Host-provided and not shipped in the Framework wheel. No permission to copy Apple's shared-cache images is inferred. |
| Future Linux/Windows runtime libraries | Exact libc, SSL, VC/UCRT and vendor payloads/source obligations remain unqualified until an artifact and distribution mechanism are selected. |

Source obligations depend on the exact component and delivery form. MPL-covered
files do not automatically relicense separate MIT files; mere build-tool use does
not establish that tool code is in the wheel. Source-form vendors, bytecode,
native libraries and combined works require separate analysis. A project-level
license label is not a clearance of every transitive component.

## Unresolved release gates

- No full CPython/runtime/backend redistribution is cleared by this draft.
- Complete source/object/file attribution, test-data rights, required AUTHORS and
  any additional notices, GPL/LGPL text/source correspondence and vendor changes
  must be resolved for the exact exported payload.
- The389 external OS images in the prior411-image observation are dependencies
  of that host process, not389 bundled Framework components. Their individual
  semantic versions and rights remain UNKNOWN unless separately evidenced.
- Future ready-runtime metadata does not establish a native SBOM, source offer,
  license compliance, signature authentication or permission to repackage it.
- Source Sigstore verification remains BLOCKED; this package does not retry it.

See [FS-P02 results](docs/reports/bp04-fs-p02.md). Retain this draft locally pending
owner acceptance, independent review and eventual artifact-specific qualification.

## Optional benchmark text

The optional source selection benchmark uses pinned public ECC/Superpowers text as
inert local data, outside the installed/runtime payload. See the scoped
[benchmark notices](docs/legal/bp05-benchmark-notices.md) and
[manifest](examples/selection-quality/corpus.json). This adds no blanket rights
qualification for those libraries or the future runtime distribution.
