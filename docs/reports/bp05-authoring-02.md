# BP05 — supplied-data implementation 02

**PARTIAL.** Working source code and synthetic checks now cover UCF-001, UCF-012
and UCF-052. This is the owner-approved offline source-authoring slice, using the
preserved CPython3.14.11. It is not installed FILE/SQLite/CLI/client/platform
qualification. [Exact results and raw measurement samples](bp05-authoring-02.json).
Historical [authoring01](bp05-authoring-01.md) remains unchanged.

## Implemented behavior

- **UCF-052:** immutable `PreparedPages` validates supplied bytes/manifest once and
  produces detached lazy pages. `TranscriptVerifier` checks contiguous ordered
  original text incrementally, maximal UTF-8 boundaries and final source hash.
  Known malformed/drifted streams become terminal FAIL; an incomplete valid prefix
  can resume in the same explicitly supplied context. Nothing persists a receipt.
- **UCF-052 record edges:** `validate_instruction_preview` checks exact supplied
  Source identity/revision/hash/length, context scope, manifest and canonical
  sidecar Artifact identity/length against an initial Instruction. Imported positive
  authority, program-read, emission, client or active-coverage claims are rejected.
  A supplied Source's observation fields remain declarations, not handle evidence.
- **UCF-001:** `prepare_task` validates initial Task/AcceptancePlan/subject metadata,
  criteria/revision/source-set pins, acceptance Artifact and acyclic source graph.
  The closed in-process `prepare_request` argv-data adapter accepts the same
  preparation contract for document and code tasks, denies unknown/duplicate flags,
  path intake and apply/run/activation, and returns a typed evidence-linked envelope.
  Its numeric exit_code is data; installed process exit behavior is NOT_RUN.
- **UCF-012:** `validate_catalog` checks typed names, portable paths, schema
  compatibility, declared license/provenance/notice references, resource/source
  identity links, dependencies and inert Skill/Agent state. The initial metadata
  profile accepts MIT declarations only; that is neither legal clearance nor proof
  of provenance. Known requested actions remain inert. Task correctness stays NOT_RUN.
- **Shared validation:** `SuppliedContracts` accepts only three exact pinned project
  schema documents, freezes inputs and performs no registry discovery, external
  schema fetching or unsupported-version fallback. No new dependency was added.

Code: [pages](../../src/arexon/readers/pages.py),
[instruction preview](../../src/arexon/readers/instruction.py),
[task preparation](../../src/arexon/workflows/task.py),
[catalog checks](../../src/arexon/extensions/metadata.py),
[supplied schemas](../../src/arexon/contracts/supplied.py).

The source limit remains16MiB by default, configurable defensively to256MiB.
A17MiB synthetic override is tested; this does not admit a native task or prove
256MiB capacity. Snapshots refer to immutable supplied bytes and require an explicit
matching context at use. They cannot observe live changes or re-admit access.

## Tests and measurements

**35 methods PASS normally and under `-O`**, with `-I -S -B` on the preserved
runtime:17 page tests,14 task/catalog tests and4 Instruction-preview tests. The
preceding13 page methods remain in the regression. Tests cover positive/negative,
UTF-8 boundary, limits, stale-context, malformed/schema drift, forged status,
wrong-project/revision/hash/record edges, cycle and callback-type cases. The previous
source snapshot supplies an independent exact-frame/result equivalence oracle.
Selected I/O entrypoint/new-import denial plus static review confirms the narrow
kernel scope; it is not OS enforcement or proof against existing native aliases.

Three steady-state wall/CPU samples per operation, one warm-up, synthetic1MiB
source/64default pages; tracing is a separate run with inputs allocated first:

| Operation | Previous median wall | Current median wall | Previous traced peak | Current traced peak |
| --- | ---: | ---: | ---: | ---: |
| All pages, previous full revalidation versus prepared snapshot including construction |460.014ms|7.270ms|9,502,717B|5,267,485B|
| Supplied full transcript verification |52.836ms|46.702ms|7,489,335B|287,484B|

Current unchanged per-page API reference:449.654ms; already-prepared materialized
pages:0.252ms, excluding constructor. Prepare-and-stream-verify:53.510ms/5,267,392B
traced peak, including initial validation. Task preparation:0.564ms; catalog
validation:0.927ms. Instruction-preview binding was not benchmarked. Profiling
separately confirmed repeated full-source hashing/replanning in the previous
per-page path; profile instrumentation is excluded from reported timing samples.
These are local observations, not cold-start, RSS/native-heap or general hardware
performance guarantees.

Canonical JSON frames plus one LF total1,074,093B for the1,048,576B fixture at16KiB
pages (25,517B overhead). At1KiB/64KiB pages overhead is408,426B/6,368B respectively;
all identities and original text remain. No model/tokenizer/provider was invoked.
Native token counts remain null; serialized bytes are not tokens or token savings.

## Acceptance and remaining boundary

The [acceptance matrix](bp05-authoring-02-acceptance.csv) retains the six unchanged
composite original criteria from the accepted Stage05 traceability. **0/6 fully
accepted =0.00% formal full-BP05 acceptance**, not a percentage of code written.
Source subsets do not qualify installed CLI, actual source/transport/client delivery
or BP08 integrated confirmation. All three UCFs are IN_PROGRESS/PARTIAL.

All seven BP05 package test groups have supplied-memory subset evidence: defective
pages, codepoint boundary, unknown native delivery, hash-not-delivery, non-code/code
fixtures, context invalidation and no paid call. These are seven scoped test groups,
not seven new acceptance criteria or100% BP05. Cache identity tests do not observe
live source/access freshness, and argv-data tests do not qualify a real CLI.

Further integrated work requires actual admitted FILE/current-permission observations,
C06 revision/persistence and permitted C09/installed transport tests. The candidate
modules remain outside `APP_FILES` and the reference wheel. No new CLI or native
client support is advertised. Current limitations and release criteria are preserved.
No success of supplied data authorizes a source, operation, publication or task gate.

## 87-capability progress snapshot

Implementation counts and percentages use each phase denominator; round half up
to two decimals. Functional, platform and ECC qualification remain separate in the
[full register](capability-progress.json). Zero capabilities are fully qualified.

| Phase | Total | NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | PARTIAL | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 75 (86.21%) | 6 (6.90%) | 0 (0.00%) | 0 (0.00%) | 6 (6.90%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 3 (33.33%) | 0 (0.00%) | 0 (0.00%) | 6 (66.67%) | 0 (0.00%) |
| MVP | 8 | 5 (62.50%) | 3 (37.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 32 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## Foundation and preservation

FS-P03-B remains **BLOCKED** at its existing verifier/isolation prerequisites.
No blocked operation, crypto verification or forced termination was retried.
No candidate download, runtime rebuild, backend/system/Homebrew change, publication
or PR11 merge occurred. Six protected reference hashes are unchanged: bootstrap,
state owner, runtime executable, build manifest, pinned source archive and old wheel.
That check does not requalify every runtime member or native library.

All11 [limitations](foundation-limitations-matrix.md) remain open with their original
whole-ID statuses/removal criteria. The [87-ID register](capability-progress.md)
updates only the three attributed capabilities; platform and ECC statuses are not
promoted. Local before-source/test/measurement/review receipts are retained; no
full repository/runtime copy or test environment was created. Shared free-space
changes are recorded separately and cannot be attributed to this task alone.

Independent source review **PASS** for the22 exact candidate paths, with an
independent35-method normal/-O execution. Two code P2 findings were fixed and tested:
terminal failure after final source-hash mismatch, and cyclic Task source-parent
metadata. The required per-phase reporting snapshot was also added after review.
No actionable finding remains in this bounded review. Exact candidate
identity, aggregate algorithm and receipt checksum are in the machine-readable
report. The review does not certify native/installed/platform/legal scope.
