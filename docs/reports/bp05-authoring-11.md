# BP05 authoring11 — product integration candidate

Status: **PARTIAL**. The owner accepts the frozen hybrid MVP candidate; formal
criteria and historical authoring10quality results are unchanged. No selector
optimization, new selection benchmark, native pilot or actual A/B/C trial ran.
See the [short product path, eight mechanisms, four blockers and real pilot](../development/macos-pilot.md).

## Completed implementation

- Existing C09 build/lifecycle tools accept explicit `bp05` payload profile:
  48 original application files / 53 wheel entries,463,192 source bytes, zero runtime
  dependencies. The BP04 default keeps its exact 26 application files. Both exact
  payload sets retain archive SHA, RECORD, MIT/license, receipt/path and ownership
  checks; uninstall never infers arbitrary new owned paths. No backend/wheel build,
  install, uninstall, update or rollback was executed. This is a candidate recipe,
  not a new qualified artifact. Current unpublished version remains 0.1.0a4; pin
  profile+source+wheel digest, not version alone.
- `HybridCLIHost` binds the prepared hybrid result to existing C08 task/context/page
  routes. It verifies the original session snapshot before projecting requirements,
  independently matches the prepared request digest, and refuses changed input,
  stale sessions/plans or replaced source pools. Required role guidance and all
  original instruction pages survive this composition. Narrow read-only access
  to the frozen session-owned packet avoids modifying the selector. No native
  file reader, state write, client launch, agent execution or permission is added.
- `UsageWindow` parses bounded supplied App Server notifications for one thread,
  uses cumulative end-start rather than summing snapshots/`last`, keeps cached input
  as a subset and missing cache-write observations UNAVAILABLE. Bad frames/resets/
  regressions invalidate the interval. Monitor-native token fields stay UNAVAILABLE;
  attached supplied data remains UNVERIFIED/NOT_QUALIFIED with child coverage UNKNOWN.
  No actual token consumption or savings were measured.

The official [App Server schema generator](https://learn.chatgpt.com/docs/app-server)
ran once using the installed Codex package 0.177.4: exit 0, 333 files / 4,150,961 logical
bytes, exact usage schema SHA `aba4f6c7e4a19b2b842c08ee793b57000c07dafd57b922ad0d8e7c76609108c2`.
It reported a denied PATH-alias creation; no retry or repair occurred. No live
server/conversation, login/model call or runtime installation was started. This
new static generation operation is distinct from the closed denied sandbox test.
Generated schemas stay ignored local evidence and are not shipped. Schema shape
alone proves neither live availability nor provider semantics/authenticity.

## Tests and independent review

197 source methods PASS normal 4.459s and optimized 4.402s on the retained interpreter:
all 180 previous methods plus 17 new unit methods. Focused RED/GREEN cases precede the
implementation. ZIP fixtures exercise exact legacy/candidate sets and RECORD/extra
payload rejection; these are data vectors, not actual built-wheel lifecycle tests.
The retained real BP04wheel separately passes current read-only SHA/31-entry/RECORD/
license validation. No extraction/install/bootstrap occurs in that check.

Independent review found one P2: prepared-request projection could hide changes to
original requirements/mandatory flags. A failing negative test reproduced it; an
exact original-session digest check before projection resolves it. Independent
15 methods PASS normal/optimized across the two scoped reviews (10 data-only methods
0.069/0.060s; 5 prepared-CLI methods 0.342/0.332s). Final eight-file code fingerprint
`fa6b573d38ef6fba163cd66d101cec2c2e3a2868d2a018e96381fa789da3d209`;
no remaining actionable source finding in that scope. This is independent AI review,
not human GitHub approval or native/product qualification.

Selector source remains exactly
`ad550a1d1d59c9325dd4669afa5e96a819ac563b1d930901990cc946053ca7d4`.
All selection/cache code is unchanged; pre-existing test sources remain in place
and the original 180 test methods still pass. The earlier
18-file package fingerprint changes only because the Performance Monitor now has
the usage attachment; its exact historical source is retained separately at SHA
`d01dc4051b9741e35d8143df5c4291446443ece7d41d1fb90de3d724849b9553`.
No historical timing/quality result is silently relabeled as a current measurement.
No new performance benchmark is justified by this integration slice; normal/-O
suite durations are test-run observations, not end-user latency qualification.

## Execution and owner action

All four prerequisites remain open: permitted exact isolation; matched effective
Codex/ECC/AreXoN configurations; built/installed/native BP05 and client handoff;
authenticated live usage with pre-selection baseline/model/child semantics.
Code/shape readiness improved for the latter two; no prerequisite is falsely closed.
The [pilot guide](../development/macos-pilot.md#four-execution-prerequisites) assigns
each action, responsible party and closing evidence. The first real project is
this Framework repository, with a bounded current-command usage-note task.
No parallel project, production state or global configuration is touched.

Owner action: send the already retained narrow technical question via the official
[OpenAI Support chat](https://help.openai.com/en/articles/6614161-how-can-i-contact-support),
requesting a version-matched supported single command boundary with all required
deny/traversal/child/network protections. Do not send the diagnostic ZIP. No question
was sent automatically. A generic workspace profile is not proof of policy
equivalence. Do not retry the denied nested sandbox or use full access/unsandboxed
fallback. A support response/new reviewed conditions must precede activation/tests.

The pilot and all 27prepared real comparison trials remain **NOT_RUN**. Actual final
quality, input/output/cache tokens, task wall time, errors/corrections and preparation
cost remain UNAVAILABLE. Include catalog/model selection and all participating child
work in any future total; a first nonzero usage event is not a free baseline.
No simulation, token estimate or superiority claim replaces these missing trials.

## Preserved accounting

All 87original IDs/phases/statuses, functional/platform/ECC axes and acceptance
locators remain. Only UCF001/012/052/082/083 scope/evidence updated. All 11canonical
foundation limitations remain unchanged; Seatbelt and FS-P03-B separately BLOCKED.
Six original integrated BP05 criteria remain PARTIAL, 0/6 full PASS. Reference runtime,
source archive, build manifest, wheel, bootstrap and state owner are unchanged.
No runtime rebuild, dependency installation, system Python/Homebrew change,
publication, PR11 merge or BP06. Exact source/review/check/storage pins are in
[JSON](bp05-authoring-11.json) and external local manifests.

| Phase | Total | NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | PARTIAL | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 87 | 73 (83.91%) | 8 (9.20%) | 0 (0.00%) | 0 (0.00%) | 6 (6.90%) | 0 (0.00%) |
| Foundation | 9 | 0 (0.00%) | 3 (33.33%) | 0 (0.00%) | 0 (0.00%) | 6 (66.67%) | 0 (0.00%) |
| MVP | 8 | 5 (62.50%) | 3 (37.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Alpha | 32 | 30 (93.75%) | 2 (6.25%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Beta | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| RC | 2 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Stable | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Future | 11 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

Storage: before 60,211,200,000 B, after 59,801,600,000 B free. Owned private evidence 4,250,902 logical bytes / 357 files at inventory, all KEEP; inventory excludes itself and later final receipts. Hostwide free-space delta is not task usage; APFS exclusive allocation unknown. Existing CRITICAL/unverified large-write gate remains. Only small source/schema/evidence work; no manual cleanup, full copies or global ledger mutation.

Documentation/security embedded payloads, exact87register/delta validation, relative-file links, limited19-file privacy/secret/whitespace patterns and diff checks PASS. YAML validation is NOT_RUN (optional PyYAML unavailable); hosted CI/native checks remain NOT_RUN. Final report/source review receipts are retained externally; no self-referential report hash is asserted.
