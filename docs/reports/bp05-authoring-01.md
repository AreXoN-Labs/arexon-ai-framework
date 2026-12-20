# BP05 authoring01 — bounded UTF-8 page kernel

**PARTIAL — authored memory-only subset; installed/FILE/native qualification NOT_RUN.**
The owner conditionally accepted the previous local BP04 dependency and authorized
synthetic offline FILE/metadata-only BP05 authoring. FS-P03-B remains independently
BLOCKED. This package does not substitute for B's authentication/isolation gates.

## Dependency check before implementation

| Open limitation | Consequence for this slice |
| --- | --- |
| L01 unavailable Python cells | No additional platform/interpreter support claim |
| L02 hosted macOS cache | Prior local evidence retained; hosted qualification not claimed |
| L03 Windows DENIED incident | No Windows product/native execution or reliability claim |
| L04 native provenance/isolation | No native acquisition/worker/client; supplied-byte authoring only; actual product isolation remains blocked |
| L05 licenses/notices | Original project code and existing stdlib only; no external implementation copied or new dependency |
| L06 Windows safe handles | No FILE acquisition backend integration; Windows remains unsupported there |
| L07 bounded Git | No Git/remote source operation |
| L08 native discovery/delivery | No effective-profile/native receipt claim; supplied transcript is data |
| L09 recovery beyond metadata | No retained source objects, database writes, backup or replay |
| L10 SQLite profile | No SQLite/provider integration; B's actual provider remains unqualified |
| L11 per-build integrity evidence | Existing installed artifact unchanged; no fresh installed-product PASS inferred |

## Implemented code

[pages.py](../../src/arexon/readers/pages.py) builds the existing seven-field
ReaderManifest sidecar from supplied immutable bytes. It preserves exact UTF-8,
CRLF/BOM/combining characters, selects maximal codepoint-safe chunks, and enforces
1024..65536page bytes,4096pages and a fixed16MiBsource bound for this authored slice.
The specification's separately admitted configurable capacity up to256MiB is not
implemented. Invalid UTF-8/NUL,
missing/reordered/overlapping pages, changed bytes/revisions/plans and invalid
selectors reject explicitly. Empty sources return no fabricated manifest/page;
a future qualified caller still owes an explicit empty-source exclusion.

Page extraction returns exact supplied text and identity metadata. Transcript
verification requires ordered full text, validates chunks and reconstructs source
identity in linear passes. Each independent page extraction revalidates the full
supplied source; no whole-session performance/cache-saving claim is made.
Hash-only acknowledgments and forged native receipt
fields are refused. A complete supplied transcript keeps source acquisition
NOT_RUN, sink receipt NOT_OBSERVED, client delivery/active coverage UNKNOWN and
application NOT_RUN. It proves neither provenance nor actual transmission.

A closed context identity binds project/source set/policy/config/bundle/client/
transform/permission scope/session epoch. Changed inputs invalidate the key;
key equality alone never proves live permission, current source access or freshness.
C01 canonical JSON, typed errors and identity functions are reused. The frozen
schema/specification oracle is a separate test reference, not called in the kernel.

No public port/CLI, Source snapshot, C06 state, native adapter or C09 app allowlist
integration was added. The existing wheel cannot import this candidate through its
admitted payload. Actual safe FILE acquisition, task preparation, metadata checks,
typed state/CLI flows and real sink receipt work remain pending their relevant
qualification/dependencies. This is source authoring progress, not completed BP05.

## Actual verification

[Thirteen focused tests](../../tests/test_bp05_pages.py) PASS on the preserved
CPython3.14.11 in isolated/no-site/no-bytecode normal and optimized execution.
Initial RED was the missing module, followed by implementation and behavioral GREEN.
These are trusted-source maintainer pure-data tests under the allowed execution
environment, not the previously denied installed-product/sandbox command.
No sandbox-application retry or product execution without its required isolation.

Coverage includes a48-case boundary family, independent frozen fixture/schema
oracle, invalid encodings/types/NUL, real source/page limits, repinned malformed
manifests, missing/reordered/truncated/substituted/hash-only transcripts, every
context dimension, callback-bearing Python keys and honest unknown delivery/coverage
states. Finite guards deny selected file/schema-registry/network/process entrypoints
and new SQLite/ctypes imports during kernel calls. Existing native aliases are not
covered by that import guard; independent source review checks that this kernel
has none. These checks are not OS sandbox/native enforcement qualification.

The existing134BP01–BP04 case inventory and qualification tools remain unchanged;
their completed tests were not repeated. Installed/actual-FILE/C06/native/hosted
regression is NOT_RUN, still subject to the known product-execution gate. No
artifact was built/released and no full UCF or platform support is claimed.

Only UCF-052 moves to IN_PROGRESS/PARTIAL for this authored algorithm subset;
UCF-001/UCF-012 remain NOT_STARTED. All87IDs, phase denominators, platform/ECC
axes and11open limitations are preserved. Full status counts/percentages by phase
are included in the machine receipt and [derived register](capability-progress.md).
Independent review covers code, negative cases and this boundary; native/source/
sink admission and full BP05 acceptance remain separate.
