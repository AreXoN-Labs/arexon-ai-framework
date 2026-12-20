# BP05 authoring04 — connected source MVP

**PARTIAL overall; supplied-data implementation/tests PASS. Installed/native qualification remains separate.**

The existing C08 adapter now connects task preparation and views, declared requirement matching, inert agent/skill dependency selection, required instruction preparation, selective context, typed page reads and an in-memory client packet. The [source guide](../development/bp05-mvp.md) documents exact commands, pins, bounds and errors; the [complete synthetic example](../../examples/bp05_mvp_cli.py) is executable with the preserved interpreter. No replacement framework, dependency or native launcher is introduced.

The scenario chooses2/3 skills including a dependency and1/2 agents, with1 required instruction and6 verified pages. Unselected library bytes are absent. Selection inspects all catalog metadata but transports selected content only. Requirements are declared action names, not natural-language reasoning or a competence/permission claim. Context responses expose the delivery-plan Artifact and required Instruction manifest pins; the next read/handoff commands use only those response identities. Agent running, file export and native client launch remain unavailable.

## Verification and measurements

76 source methods PASS normally and under `-O` (26 new,50 retained), using CPython3.14.11 `-I -S -B`. This includes the response-only CLI chain, exact page integrity, missing/unknown/duplicate/foreign inputs, stale scope/packet/manifest pins, selective-content canary, safe human presentation, failure/cancellation and final response validation cleanup, monitor tracing/limits and the preceding BP05 regression. Existing runtime2.0/project dispatch is covered at source level. The I/O guards mock selected entrypoints and new imports; they are not OS enforcement or proof against existing native aliases.

Both demo processes exit0 with12 successful route calls and6 COMPLETE_IN_SCOPE supplied transcript pages. Deterministic semantic fields match; generated observation IDs/timestamps, response digests and timing fields vary. This is a source harness through the existing parser/dispatcher, not the installed main entrypoint or actual product FILE ingestion.

Three uncached/cached trials in an already running process, setup/imports excluded. Timings below are untraced; Python allocation peaks come from separate traced trials and are not RSS/native heap. All raw samples and source/log SHA-256 receipts are in [the machine-readable results](bp05-authoring-04.json). No comparison with Codex/ECC, speedup or token-savings claim.

| Operation | Median wall | Median process CPU | Separate traced peak |
| --- | ---: | ---: | ---: |
| Uncached supplied plan | 14.930 ms | 14.909 ms | 278,631 B |
| Cached supplied plan view | 3.160 ms | 3.161 ms | 115,477 B |
| Stream and verify all pages | 1.098 ms | 1.097 ms | 55,769 B |

Context metadata: 9,135B; serialized page frames: 8,120B; original instruction: 5,520B. These are byte sizes, not tokens. The monitor records individual preparation, context inspection, page read and client-preview stages; native input/output/cache token counters remain null/UNAVAILABLE. Sampling is bounded at1000 observations, with explicit INCOMPLETE instead of silent loss. Existing tracing is not reset or stopped.

## Independent review and boundaries

Independent AI package review **PASS** on the16-path snapshot
`9d467c80e70497247e405e6fcc3d7b5c7d4f0b61fe8b045b7ba85617e1bd937b`
(SHA256 of compact sorted JSON mapping paths to file SHA256, before this receipt-only
finalization). The reviewer independently ran the final26 MVP methods normal/-O;
it had also run the preceding75-method full suite and both demos before the final
instrumentation/response-cleanup deltas. It verified the author's current76-method
normal/-O logs, refreshed demo receipts and raw measurements against source/log
hashes. This does not claim an independent76-method full rerun. The independent
evidence is the reviewer tool transcript, separately from author logs. No remaining
actionable finding in this bounded source scope. Seven grouped P2 findings were
resolved with negative regressions:

- Detached Source page metadata prevents caller mutation of cached source identities.
- Tracing start failure releases the cooperative lock; actual external/busy tracing state is reported without resetting external tracing.
- Final packet pin binds manifests, task-data exclusions, declared requirements and instruction request identities separately from the core context pin.
- Instruction page API requires the caller current_scope and rejects drift.
- Human page presentation escapes terminal control characters while JSON preserves exact decoded text.
- Typed context responses expose delivery-plan Artifact and Instruction manifest pins for a complete adapter-only command chain.
- All failed/cancelled requests, including final envelope validation failure, clear cached preparation and gauges; unexpected exceptions re-raise rather than hiding bugs.

Current authority is NOT_ADMITTED; source observation/storage are NOT_RUN; native delivery and active instruction use remain unknown. The original six composite acceptance criteria are still6 PARTIAL/0 fully PASS. This is not a0% code-completion claim. Required installed/FILE/C06/C09/native-client and BP08 integration cannot be replaced by source tests. Unchanged BP01–BP04/FS-P03-A native suites were not repeated. The reference runtime/source/build/wheel and the C09 installed allowlist are unchanged; six protected reference hashes were checked.

All11 foundation limitations retain statuses and release criteria byte-for-byte. Isolation diagnostics remain closed BLOCKED; FS-P03-B remains BLOCKED with no retry or intake. No new dependencies, runtime rebuild, large copies, system configuration, publication or PR11 merge. No BP06 workflow/config or BP07 budget/native-token accounting is implemented by this slice; local monitoring is the explicitly authorized MVP foundation. Next dependent qualification is the existing admitted-execution integration path, not another diagnostic audit.

## 87-capability implementation snapshot

UCF-001/012/052 gain source MVP evidence while remaining IN_PROGRESS/PARTIAL. All original IDs/phases and platform/ECC axes are preserved. No new full capability closure is claimed. Phase percentages use each phase denominator, half-up to two decimals.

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
