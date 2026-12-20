# FS-P03-A — qualification exits repaired

**FS-P03-A PARTIAL overall: PASS for the executed maintainer-tool scope;
installed-product regression with the new runner BLOCKED before execution.
Overall BP04 remains PARTIAL/HOLD.**
The PBS architecture direction is owner-accepted; artifacts are not authenticated
or admitted. No runtime download/build/replacement, BP05, publication or PR11 merge.
Source checkpoint: `8ba2b0f76103fb321601bfc5423da8a9778a0829` plus local reviewed edits.
[Machine receipt](bp04-fs-p03-a.json), [matrix](foundation-limitations-matrix.md),
[next execution order](../planning/bp04-runtime-package-b.md).

## Actual repair

Both runners previously produced PARTIAL for a required skip but exited0 because
`unittest.wasSuccessful()` permits skips. A failing subprocess test reproduced this
in both before the repair. CI likewise accepted PARTIAL and had no nonzero final gate.

Shared stdlib-only [report policy](../../tools/qualification.py) now checks the
reviewed [134-case catalog](../../tools/qualification-cases.json): BP0129,
BP0229, BP0324, BP0452. Missing/duplicate/unexpected IDs, incomplete or inconsistent
counts/diagnostics, unsupported profiles, false PASS and arbitrary N/A are rejected.
CI also rejects non-JSON NaN/Infinity constants, numeric overflow to infinity and duplicate object keys.
No product cases or admissions were removed or weakened. N/A requires the fixed
case, exact reason and declared OS; true POSIX/Windows distinctions remain separate.

Runners return0 only for complete local-product PASS. Every started test outcome,
failure/subtest traceback, skip and startup/cleanup error is retained in JSON.
CI preserves child stdout/stderr and raw JSON even if invalid, independently checks
content and process exit, writes a failed final verdict on failure, and keeps raw
producer status separate from stage verdict. A PASS report with runner exit7
therefore has stage FAIL. Local product, native profile, platform qualification and
distribution are distinct axes; these tools do not certify the latter three.
The existing workflow now schedules maintainer gate checks normal and optimized;
hosted execution of these local changes is NOT_RUN.

## Executed tests and limits

[Behavioral tests](../../tests/test_qualification_gate.py): **7 unittest methods
PASS normally and with `-O`**, including **62 recorded top-level subprocess cases
per mode:5 expected zero and57 expected nonzero**. Aggregate fixtures launch the
actual runner main functions in child processes. Synthetic unittest bodies and
build/native dependencies are explicit fixtures; none of these records qualifies
a real product wheel or native platform. Twelve additional OS/suite data profiles
exercise Linux/macOS/Windows applicability and unjustified N/A refusal.

| Tested behavior | Observed result |
| --- | --- |
| Complete case set and justified N/A | Exit0, local-product PASS only |
| Required SKIP/BLOCKED/PARTIAL/NOT_RUN; empty/missing/duplicate/unknown case | Nonzero |
| Assertion/error/subtest/startup/cleanup failure | Nonzero, diagnostics retained |
| False PASS, invented N/A, wrong suite/platform/catalog, bool counts | Nonzero |
| Missing/malformed/duplicate-key report, missing/contradictory gate diagnostics | Nonzero, raw evidence retained |
| Below-floor provider observation; inflated distribution axis | Nonzero |
| Producer PASS+exit7; build and late measurement error | Nonzero final/stage verdict, retained diagnostic evidence |

Attempted installed BP02 regression under the retained OS sandbox plus an additional
source-write denial stopped with exit71: `sandbox_apply: Operation not permitted`.
**No Python/product process started.** BP03/BP04 dependent executions NOT_RUN.
No retry, escalation or unsandboxed workaround was used. A prepared34-file input
pack also had static fixture/schema/operator gaps; review identified these, and a
44-file v2 pack with those inputs is retained as **PREPARED_NOT_EXECUTED**. The first
attempt/manifest remains unchanged. This does not constitute a passed preflight or
executed regression. A future admitted run must recheck complete input closure.

Full installed BP01 was not repeated: its runtime-copy cache fixture exceeds this
package's20MiB budget. Unchanged accepted ETAP02 evidence remains historical:
BP0129PASS, BP0229PASS, BP0322PASS+2true N/A, BP0451PASS+1true N/A; native13PASS+
1PARTIAL. It is not relabeled fresh qualification of the changed runner. No product
source/runtime/schema/backend change occurred. Source/wheel/runtime/manifest hashes
are checked separately in the machine receipt.

## Review and acceptance boundary

Independent review found and resolved: contradictory CI stage PASS after nonzero
exit, nonportable synthetic N/A/provider fixtures, unchecked gate diagnostics and
incomplete prepared regression inputs, and non-JSON numeric constants. Final exact-content review and evidence
locator are recorded in the machine receipt. This is AI review, not GitHub approval
or native/legal certification.

Recommend **conditional acceptance of the existing bounded local BP04 dependency
for synthetic offline FILE/metadata-only BP05 authoring**, after explicit owner
scope acceptance and separate BP05 authorization. The current installed-runner
regression gap must remain explicit and requires a genuinely authorized enforced
execution context before fresh product/native evidence. Do not admit real native
inputs/clients or new runtime profiles through this recommendation. Windows safe
handles, extended Git, retained-object/hot-journal recovery, crypto and shipment
rights retain their operation-specific gates. Full BP04/platform/distribution PASS
is not recommended. BP05 has not started.

All11 original limitation statuses remain open; the false-green tooling defect
inside L02/L10/L11 is repaired, not their missing platform/provider evidence.
The87-capability register retains all IDs and statuses; only evidence/continuity
metadata for the three BP04 candidates is refreshed. Counts/percentages for all
six statuses and all phases are preserved in the machine receipt and derived
[progress register](capability-progress.md); no capability or ECC parity promotion.

The20MiB cap covers incremental code/evidence and two small allowlisted source
packs, not preserved runtime/source storage. Raw normal/optimized and pre-correction
evidence is retained in ignored local working storage. No environment/repository
clone or existing evidence deletion. Final allocation/accounting is in the receipt;
free-volume variation is not attributed solely to this task.
