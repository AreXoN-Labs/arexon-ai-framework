# SM-01 local qualification and continuity

Scope is retained CPython 3.14.11 on macOS arm64, native Codex CLI 0.179.0,
and trusted local work. The accepted central 0.1.0a9 and the isolated
development payload are separate. See the [accepted daily qualification](daily-codex-qualification.md),
[full capability register](capability-progress.md), [native-client contract](../architecture/system-design/system-architecture.md#governing-contract-for-native-clients)
and [operator guide](../user/codex-project.md#disconnect-and-recover). The full
acceptance criteria remain in the [unified catalog](../research/unified-capabilities/capability-catalog.json).
Open criteria below define a narrower repeatable claim for the local product
and identify its remaining gaps.

## Qualification criteria for all 18 core capabilities

The catalog gives each of these capabilities a behavioral criterion (C1) and a
shared evidence criterion (C2). C2 requires independent observation of the exact
artifact, source revision, client and platform, with the mandatory relevant
tests passed and unresolved scopes retained. The methods and outcomes below
qualify the stated observations. The formal total and platform-specific evidence
use separate fields. A local pass covers only the named trusted macOS path.
An unverified distribution channel or another platform has separate evidence.
Missing evidence in the stated macOS path is listed in the relevant row.

| Capability and C1 | Satisfied in the observed scope | C1 still open | C2 evidence and remaining limit |
| --- | --- | --- | --- |
| **UCF-001** Task interface. Handle code and document tasks through the same command, deny invalid or unauthorized actions, and link outcomes to evidence. | Native read-only execution completed the code and document fixture through the same command. An unknown flag and invalid preparation failed before launch. The native sandbox denied a write. Process exits and native turns have separate digest evidence. | The read-only command meets the stated C1 locally. Interactive and writable entry points have separate evidence. | Native CLI 0.179.0, installed baseline for guidance, exact source launcher and read-only sandbox observations. |
| **UCF-006** Tool contracts. Reject invalid input before invocation and distinguish typed execution and validation outcomes. | Real stdio and native App Server preserved versioned success and error envelopes. Invalid input was rejected before invocation, with a different result for a callback refusal. Exact-fit replies retain their previous byte budget. | The native a9 stdio path passes the observed contract. Interactive display and other clients have separate evidence. | Isolated admitted development artifact and native CLI 0.179.0 App Server; retained counters also cover pre-invocation validation. |
| **UCF-010** Instruction discovery. Enumerate applicable sources in exact order and withhold completeness when effective overrides are unresolved. | A native nested fixture delivered root, overriding middle and leaf guidance in order, and excluded the shadowed middle file. The job observer pinned the resulting native instruction item. | Effective source coverage beyond the bounded fixture, including unresolved managed or profile overrides, remains unknown. | Both native task logs were checked against distinct fixture markers; C03 synthetic adapter fixtures retain separate evidence. |
| **UCF-011** Bundle manifests. Validate supported versioned manifests and reject unknown mandatory fields and undeclared executables. | The 840-resource installed inventory was verified. The operator refused incompatible and unknown catalog fields, imported a valid selected skill and preserved the project on repeat. | Removal and other supported bundle lifecycle paths retain their existing evidence limits. | C04 closed manifest and executable-denial fixtures plus an admitted daily operator run. |
| **UCF-012** Skill metadata. Reject invalid names, paths, incompatible schemas and absent mandatory provenance. | Actual operator calls rejected invalid skill identity, path, schema and missing license. C04 and the packed manifest enforce source and author declarations before use. | Broader external origins and metadata at other entry points require their own evidence. | Installed operator regression and supplied bundle checks. Syntactic acceptance makes no task quality claim. |
| **UCF-019** Permission policy. Evaluate explicit grants with default denial and prevent authority escalation via imported data. | Scoped grants, revocation and untrusted instruction cases retain their BP02 evidence. Native App Server read the fixture and denied a write under the read-only policy. | Remaining writable operator paths retain scoped qualification. | Installed contracts, grant regressions and an actual native no-effect denial. |
| **UCF-043** Completion gates. Reject missing, stale, mismatched and failed evidence. Preserve unknown outcomes and scoped owner decisions. | The durable operator fixture rejects missing, stale and mismatched evidence before transition, then records an eligible result with a reference to the durable record. Required-check failure remains a separate tested outcome. | Interactive and writable client orchestration retains its own qualification. | Earlier a9 tests used synthetic identities. The development build later passed an isolated owner-attested stale-file refusal and durable completion trial. |
| **UCF-044** Configuration trust. Bind capabilities to canonical configuration and re-evaluate changes without activating discovery. | Exact launcher and installation consent, controlled OFF, and reversible owned project config. Native trust was observed separately. | Reverify every supported native activation/override path against the exact admitted installation. | Native trust and profile tests cover the observed local path. Managed settings and wider clients remain open. |
| **UCF-051** Instruction hierarchy. Resolve sources deterministically with scope and conflict records; keep unknown precedence unresolved. | Scoped framework policy orders mandatory prerequisites, deduplicates aliases and preserves native authority. | Native nesting and framework dependency ordering have separate observations. Combined conflicts across all effective managed and profile sources remain open. | Rule regressions cover framework ordering. Native combined hierarchy evidence is still partial. |
| **UCF-052** Complete delivery. Verify ordered full text, original boundaries and reject missing, truncated or changed frames. | Ordered prepared receipts, changed-frame rejection and encoded-size pagination. Native a9 returned both mandatory fixture bodies once, in dependency order, with intact original boundaries. | Delivery of the fixed a9 MCP packet is observed. Model consumption and complete delivery across other effective native profiles remain open. | The a9 native response had one text packet and a terminal marker. Earlier a6/a7 evidence remains separately pinned. |
| **UCF-053** Snapshot identity. Bind revision/path/content and reject drift without changing outputs. | FILE snapshots, Git object identity, missing and changed sources, and ancestor replacement are covered. Batch recall reports affected sources and keeps storage unchanged. | Exercise all supported source types, revisions and large individual source boundaries through actual local clients. | FILE behavior is covered in regression and installed memory tests. Broad adapter and revision coverage remains open. |
| **UCF-056** Token telemetry. Report measured input/output/cache with provenance and preserve unknown or estimated values. | The registry observer assigns native log sessions by canonical header and nested project scope regardless of integration state. Auxiliary, partial and unknown scopes retain separate treatment. A validated MCP success remains visible in a partial log without asserting complete session counters. | Measured native counters are distinguished from estimates. Provider billing and sessions outside the available records remain unobserved. | A full local header audit and a bounded UTC-day metrics capture ran without a model. |
| **UCF-059** Operation journal. Record task, action, result, environment and limits with digest-linked evidence and separate states. | Managed-operation IDs, exact before/after pins and pending effects remain visible. Successful verification CLI results now reference the persisted review or task record. | General evidence export across optional operations remains open. | Durable review, cancellation and scoped journal regressions cover the stated local operations. |
| **UCF-060** Independent review. Record distinct authorship/review, exact version and loss of approval on drift. | An archived review retains distinct scoped identities and remains historical after reopen. Missing or changed evidence prevents completion; an eligible operator receipt points to the durable task record. | Standalone client attestation and broader usage remain unqualified. | The isolated development trial used an independent human operator attestation. Framework account authentication was outside the trial. |
| **UCF-065** Lifecycle. Plan owned changes before apply; reject unsafe paths and preserve unrelated files across install, rollback and uninstall. | Exact lifecycle tests install a9 over a8 in an isolated configuration, exercise rollback, and preserve the original installation. The controlled central a9 install retains a prepared exact a8 rollback. | **Local PASS** for the owner-operated macOS lifecycle using a pinned daily-local wheel and owned state. Public signing, official runtime redistribution and broader system deployment have separate evidence. | BP01 29/29 and update/rollback 20/20 on the retained macOS arm64 runtime. |
| **UCF-067** Rights intake. Record exact artifacts, notices and boundaries; pending rights block reuse. | Checked MIT original inventory, 840 pinned resources and separate authenticated vendor intake. | External resources, data, models and redistribution rights need their own approvals and evidence. | Admitted local bundle verified. Third-party rights and redistribution stay open. |
| **UCF-068** Privacy. Scan exact outgoing bytes and history without exposing suspected values and state the detector limits. | Complete local Git content/history checks, synthetic fixtures, bounded literal-path partitioning and manual publication review. | **Local PASS** for the bounded Git diff/history scanner with manual review of its findings. Other destinations and formats have separate evidence. | BP07 and repeat exact outgoing reviews qualify this publication path. The scanner has finite coverage. |
| **UCF-069** Workspace and state. Isolate canonical projects, evidence, configuration and memory. | Registry-bound observation, scoped cited memory and digest-bound recovery preserve independent project state. The a9 owner CLI rejected reading another project’s memory and a8 reopened the original facts. | Wider project pilots and interactive same-thread recovery remain separate. | The isolated a8/a9 round trip preserved memory bytes. Existing registry and recovery regressions cover the stated roots. |

## Recovery checks on macOS

- **PASS**, interactive Codex CLI 0.179.0. With an unavailable AreXoN executable
  configured as optional, a native read-only task returned `double(21) = 42` in
  37.227 seconds according to the completed-turn event. The two fixture files'
  digests matched their prior recorded identities. This is a functional check.
- **PASS**, local Codex App Server. Reopened that exact native thread, saw its
  prior result and confirmed no AreXoN tool available. The App Server probe
  submitted zero additional model turns.
- **BLOCKED**, interactive TUI resume in this environment. The client returned
  a workspace requirements error at `account/read` on both attempts. The
  App Server verified native thread recovery, with interactive re-entry still
  unqualified.
- **PASS**, admitted development payload over actual stdio. A blocked memory
  store and an out-of-scope support source returned errors. A subsequent
  valid support call worked. Disabling a session profile denied the next call
  on the same connection. The source, memory fixture and peer project state
  retained their prior bytes or values.
- **PASS**, local Dashboard output safety. An unsupported output target
  refused refresh. The monitor has no task execution role.
- **PASS**, source and boundary regression group. 806 tests ran with 31
  explicit skips. Five installed MCP/FILE/memory integration tests also passed.
  The source group omitted suites that require separate installed artifacts or
  intake fixtures. Earlier installed qualification remains recorded at its own
  artifact. The independent re-review passed the changed recovery boundaries.

## Local Alpha 0.1.0a7

The isolated `daily-local` wheel is
`sha256:458adf2f6b6efe1b4151ba86fe3f66efcfa1cf6b3979b0f3155a0252d76a12b8`.
The accepted central a7 is the rollout baseline. The new checkpoint
commands work on opted-in FILE memory. Stored facts remain data, and the same
source ceiling still governs every read. Search suppresses a fact and its
descendants when its source changes or is absent under a revalidated path.
The read-only query retains the source-independent facts and stored generations.
A path or ancestor that changes during observation yields an error. An explicit
restore checks the previous snapshot's exact digest, reacquires source bytes and
returns invalidated IDs. The restore has no authority over native threads or
external operations.

The normal Lite selector abstains at an ambiguous cutoff. Expanded support can
include a complete equally ranked group when it fits. The scoped text packet
still delivers required guidance with an evidence receipt. Native discovery,
actual delivery and consumption remain separate qualification claims.

### Earlier 31 skipped cases

| Cases | Reason in the prior source group | Current treatment |
| --- | --- | --- |
| 27 BP01 methods | Installed-wheel fixture absent by design from source discovery | All 27 passed in the actual 29-case BP01 run against the exact a7 wheel. |
| 3 Windows-specific denials | Platform mismatch on macOS | Genuine macOS N/A. Windows remains unqualified. |
| 1 runtime destination preservation case | Pinned CPython archive omitted at invocation | PASS when run against the retained original archive. The test stops before compilation and verifies existing data is preserved. |

The isolated retained-Python group ran 810 methods with 30 explicit skips
and no failures. The 27 separate installed-wheel cases and three Windows-only
cases account for these 30 skips. The exact-wheel BP01 run passed 29/29.
Two selected update tests passed across the accepted a6 baseline and staged a7,
covering an admitted switch, idempotency, exact rollback and removal of the staged
copy. The installed owner CLI returned the independent fact after moving its
peer source, refused a mismatched checkpoint and restored the exact prior
digest as generation three. It verified all 840 original resources and eight
required instruction aliases in one prepared text packet. Twelve BP06 checks
ran against installed a7 verification, task and state modules. They covered
evidence rejection and durable review across reopen. The independent re-review passed the changed absence, restore and update
boundaries. Retained qualification for other installed recipes remains tied to
its existing artifacts.

### Native account startup diagnosis

The prior interactive error originated at the native `account/read` request
while loading workspace requirements. The installed CLI and currently running
managed app server both reported 0.179.0. An independent native stdio connection
answered both `configRequirements/read` and `account/read` without refreshing
authentication or submitting a model turn. A read-only probe through the running
server's documented proxy timed out at initialization. The effective historical
workspace response on the failing TUI connection remains unknown. The results
narrow the problem to the native startup/connection path and do not establish
why it failed. See the [native App Server protocol](https://learn.chatgpt.com/docs/app-server).
Interactive same-thread resume remains blocked in this qualification scope.

## Targeted memory recall

The operator CLI and the opted-in memory tool can recover an explicit decision
by exact fact ID. A fresh recall reads only the sources of that entry, including
its inherited citations. Exact source authority and snapshot scope remain in
force. Altered or missing cited bytes suppress the fact. Independent notes do
not require a source reread for exact recall. A normal search still checks the
current sources of its eligible memory scope, with one initial refresh per
fresh handle. A generation change during that first read produces a conflict
before returning a fact. State and source reads remain local and deterministic. No token
or elapsed-time savings have been measured.

A separate development build exercised the owner `recall` command, direct
MCP transport and the concurrent withdrawal regression. The owner command
recovered a named decision, suppressed it after a source edit and returned an
independent note while keeping the memory file byte-identical. Direct installed
MCP tests passed 5/5. Independent review passed the corrected conflict boundary.
The accepted central a7 wheel retains the digest recorded above. The staged
development regression group ran 813 methods with 30 explicit skips and no
failures. The retained BP01 and Windows-only case groups explain those skips.

On the accepted a7 artifact, a read-only native App Server check negotiated both
opted-in support and memory. A separate native thread started with an
unavailable optional server and submitted zero model turns. This verifies
startup availability. Interactive resume through the earlier failing route
remains unqualified.



## Local Alpha 0.1.0a8

The isolated `daily-local` wheel is
`sha256:183e7c8f7c4f59199ff881336a87152becc4a53d1aad0acb0c06b2b7f04915dd`.
It combines the earlier exact decision recall with a batch of up to eight
distinct IDs. A batch uses one stable stored generation, checks the union of
cited source paths and traces changed or missing sources to affected decisions.
It reports current, stale and unknown facts separately. Single recall retains
the existing response. A bounded MCP refusal preserves the transport limit
when the complete batch is too large.

The controlled FILE case checked two sources once each for four requested IDs,
including two decisions that shared a dependency. It suppressed stale facts,
reported the changed or missing source by relative path, and preserved stored
bytes. Installed operator and MCP cases exercise the same behavior and the
oversized-response fallback. A separate local document/code pair produced two
task-bound preparation receipts. This verifies preparation and leaves native
execution and observation open.

The owner accepted the exact wheel for central local use. An isolated config
exercised an admitted switch to a8 and rollback to a7. Exact
a6 and a7 archive pins still admit those historical payloads. The installed
library inventory verified all 840 original resources.
The exact-wheel BP01 run passed 29/29. Seven installed MCP/FILE tests and two
isolated update/rollback tests passed. The retained-runtime source group ran
814 cases, with 784 passes and 30 explicit skips. Installed BP01 covers 27 of
those skips separately. The other three are Windows-only. Independent review
confirmed the source scope, single-read compatibility and wire-size refusal
behavior. Native interactive resume continues to carry its previous limits.

## Central a8 and native development checks

The exact a8 wheel is now active in the controlled macOS installation. The tested
registry retained 31 profiles with only the enabled profile's displayed version
changing. The pilot launcher selected its optional tools, the clean launch entry
exposed no AreXoN server, and cited memory retained its stored bytes and returned
the same evidence. The central 840-resource inventory was verified. A native
App Server thread still started with the optional service unavailable. The live
lifecycle journal resolves the exact a7 rollback target. The successful applied
rollback was the earlier isolated test.

With the development observer, two read-only fixture tasks used the same
non-interactive native Codex CLI 0.179.0 command. The code task returned 42 and
the document task identified the expected value. Both exited 0, matched their
manifest to an observed completed turn and preserved the fixture files. The
session logs reported GPT-6.1-Sol with high reasoning. The observer publishes
digests and the exact native terminal event. Task correctness and process exit
were verified separately from turn status.

An isolated development build also exposed the new typed MCP validation
result to the native App Server. Invalid arguments produced `INVALID_ARGUMENTS`
with `NOT_INVOKED`. A separate out-of-scope source failed inside the callback
and retained `UNKNOWN` effects. A valid call worked on the same connection.
These are functional tests. No benchmark or capability-wide quality claim
follows from them.

The 18 formal capabilities remain PARTIAL. The improved UCF-001 and UCF-006
evidence applies to the observed local entry points. Public macOS runtime
qualification and signed distribution, and qualification on other platforms,
have separate evidence requirements.

## Local qualification of read-only tasks and tool transport

Two distinct fixture tasks used one read-only AreXoN command and the same native
Codex CLI 0.179.0. The code check returned 42 and the documentation check
returned the expected color. Both process exits were zero, both native turns
completed, and the fixture files retained their bytes. The native logs show the
requested read-only sandbox and denial of approval requests. A separate
model-free App Server command confirmed a permitted read and a refused write
with the target still absent. The process receipt is independent of task
verification and uses the exact manifest and prompt digests.

The same client carried the tool-result schema version for a normal result and
both validation and callback errors. A subsequent valid call succeeded.
Transport regression covers preserving the original result at the exact byte
boundary. This qualification covers stdio and the native App Server transport.

The native instruction item contained the three fixture markers in root-to-leaf
order. It omitted the middle default instructions when a middle override was
present. The observer retains the actual native item digest, preserving the
distinction between an observed ordered fixture and a complete inventory.

The library tests exercised admitted project import with a valid bundle,
idempotent repeat, and refusal of malformed fields, paths and license
declarations. Paged catalog results copy only selected entries. Import planning
reuses captured project bodies and the exact manifest; the existing owned
change operation still checks the manifest it replaces. The scope was
functional qualification and deterministic operation checks. No token or
elapsed-time improvement was measured.

The isolated development regression group passed 205 checks, with two
Windows-only denial cases skipped on macOS. This included the contract and
grant suite; discovery and original instruction pages; project memory,
verification and durable task state; privacy preview, scoped project writes,
recovery, registry and rule selection; transport and observation. Two
separate installed operator checks passed for read-only execution and library
intake. An independent source and evidence review covered result boundaries,
native instruction provenance, the response budget and retained project data.
These observations supplement the 18-row matrix. The central a8 artifact and
its existing lifecycle evidence remain the controlled daily baseline.

## Local a9 candidate

The daily-local development wheel is pinned at
`sha256:3187c473010e2f159fcb08f1c275f23819340f0036a19dab4e195f9e23d46a54`.
It was built and installed in isolated local state on retained CPython
3.14.11 for macOS arm64. Its admitted original inventory is 840 resources.
The controlled switch to a9 is recorded below.

- The registry pass examined the native headers for all 31 registered roots.
  In the retained-window snapshot it examined 563 headers, matching 474
  distinct sessions in 10 projects. The bounded current UTC-day scan found
  and reported 51 sessions in four projects, including native sessions
  independent of AreXoN. It separated 25 root, 25 auxiliary and one unknown
  role. Two rows were partial. Later activity can change these counts.
- The capture admits scope from the native header before reading the session
  body. Nested roots take precedence, ambiguous duplicate IDs are withheld,
  and capped or partial observations do not produce complete totals. Full
  retained-window coverage was checked from headers only. Earlier token
  histories remain available through bounded date and project filters.
- Selective lexical lookup reacquires the cited lineage for matches from one
  stored generation. It suppresses stale entries and rejects concurrent
  changes. The test read each matching source once and skipped an unrelated
  one. The owner CLI round trip read identical facts from a8 and a9 with
  unchanged stored bytes and denied another project. A model-free native
  App Server check found the current fact, kept a peer project empty and
  suppressed the fact after a source edit. Full-scope lookup
  retains its existing behavior. No token or elapsed-time savings were
  measured.
- Successful operator verification reports link the committed review or task
  record. The isolated evidence case checks an unavailable subject and a
  changed one before allowing the eligible transition.
- The exact wheel passed the local BP01 tests (29), installed automation
  tests (8), and a8-to-a9 update and rollback tests (20). The separate
  regression group passed 239 tests with two Windows-only cases skipped.
  The passive monitor, memory selection and verification changes received
  an independent review.

Local candidate preparation does not extend public macOS distribution,
cross-platform qualification, or resolve all 18 formal capabilities.

## Central a9 and passive usage

The controlled C09 switch selected the pinned a9 wheel. The 31 registered
profiles retained their settings and the enabled profile reported a9. The
admitted library still has 840 entries. The existing launcher and cited memory
matched their pre-switch snapshots. A read-only native App Server connected both
tools, verified a cited result and opened a new native thread when the optional
server was unavailable. The App Server checks requested zero model turns.
The live rollback plan verified both the current a9 and exact a8 destination.
The previous isolated a8-to-a9-to-a8 run exercised the full lifecycle.

The passive observer separates successful terminal results, failures, unresolved
attempts and absent observations for the native `arexon_lite` endpoint. Current
profile settings provide no historical evidence. Root-session cohorts report
whole-session counters. Auxiliary records stay separate, and timing or token
differences between cohorts establish no performance effect. The monitor has
no additional model calls or background service.

The historical discrepancy was a calendar-boundary and capture-time difference.
In the first capture, 60 matching files sat in the local date directory, ten
started on the preceding UTC date, and 50 matched the Dashboard date. One new
session brought the later capture to 51. All 51 matching UTC session IDs were
reported. This check compares fixed captures, so the refreshed Dashboard may
show a different count.

## Accepted a9 development follow-up

The [retained macOS regression](../development/workflow.md#run-the-retained-macos-sm-01-regression)
binds the tests to an explicit admitted daily-local application, wheel, prior
lifecycle baseline and inert workflow fixture. Direct discovery without those
inputs produced missing-module and missing-environment errors. The configured
run then exposed a distinct error: unittest inserted the tests directory into
the interpreter import roots, so C09 rejected later entry points. The runner
keeps source tests, installed operators, re-entering C09 suites and the
previous-to-current lifecycle in separate processes. C09 admission itself is
unchanged. The historical 654-entry installed suite requires its own
source manifest; the current 840-entry tests run against a9.

Native Codex CLI 0.179.0 rejected malformed a9 MCP input before invocation,
carried a distinct callback refusal and accepted a subsequent valid request on
the same connection. The native response contained two authorized project rule
bodies in dependency order, each intact and present once. Native AGENTS text
stayed under the client's own discovery. The check used an isolated fixture and
submitted zero model turns.

Passive regressions now keep malformed native usage scoped to its own log,
apply the same canonical UTC start to explicit and registry-scoped inputs, and
retain confirmed MCP success in a partially recorded session while withholding
complete token and operation totals. Timestamps retain exact integer precision,
and malformed records stay scoped to the affected log. The report describes
observed sessions. Task correctness requires separate evidence.

The daily task command now rejects repeated explicit instruction paths before
rule selection can deduplicate them or stage owned files. The regression checks
that rejection leaves both the output and project guidance untouched. The
positive case verifies exact original source bytes alongside the mandatory
rules in the daily-local profile. Native and imported copies compare identical
dependency sets in canonical order, so an intact imported specialist can be
used while a changed source still fails the original ownership check.

### Local qualification decisions and independent review

- **UCF-065**. The a9 admission plus owned lifecycle tests cover planning,
  rejection of redirected paths, preservation of unrelated files, application
  of the upgrade, rollback to the admitted a8 and isolated staged uninstall.
  Central use was switched to a9. The actual rollback execution was isolated.
  This meets the trusted local macOS contract with the retained runtime.
- **UCF-068**. The local Git operator inventories the exact outgoing diff and
  newly reachable history, tests both views and emits bounded finding
  categories without rendering detected values. The maintainer reviews findings
  against the exact inventory before publication. This meets the bounded local
  Git behavior. Detector coverage remains finite.
- The independent automated reviewer inspected the local runner, passive
  monitor, daily task boundary and retained lifecycle evidence. The reviewer
  independently ran 24 focused monitor tests and seven installed daily tests
  against the retained environment. The exact publication review is scoped
  to the topic revision and covers only its outgoing objects.
- Formal overall qualification remains separate from the observed macOS path.
  Instructions outside the tested effective scopes, other clients, broader
  operation evidence, external rights and the remaining cross-platform paths
  still need their own evidence. The 36 optional capabilities retain their
  activation rules and individual limits.

## Retained macOS qualification follow-up

An isolated daily-local test build used the retained CPython 3.14.11 on macOS
arm64 and the existing 840-resource payload. Its test wheel digest was
`sha256:020a47b4ada3385a698b584fb131a38f35ee184bce8916aee93bd6566b8db01d`.
This build leaves the centrally accepted a9 installation selected.

The retained offline run on that revision collected 905 cases across 12 groups.
It passed 902, with three Windows-only exclusions and zero failures. The groups
cover 105 admitted BP02–BP04 operators, 706 source and maintainer checks, 74
current-install checks and 20 previous-to-current lifecycle checks. This
aggregate leaves the manifest-specific 654-entry suite outside its denominator.

- Explicit owner notes can be staged together. Their cited paths share one
  staging observation, and publication still rechecks source freshness and
  the stored generation. Invalid input does not stage a prefix of the batch.
  The exact single-note path remains supported on the installed a9. The
  three-fact fixture reads its cited files twice during staging, compared with
  six reads for separate staging. Both variants make two publication reads.
  The byte-ceiling fallback preserves earlier sequential behavior on a staging
  snapshot and restores that snapshot when a later fact fails. Token and
  elapsed-time gains are unmeasured.
- Tasks with fewer than two specific matching terms skip optional specialist
  ranking. Mandatory rules still run. Prepared delivery rejects missing,
  truncated and reordered frames before admitting a receipt.
- Native Codex CLI 0.179.0 returned a versioned invalid-argument envelope, a
  versioned callback refusal and a subsequent versioned success from the
  isolated build. The successful packet contained both original required rule
  bodies exactly once in order. The verifier compared the received text with
  the complete prepared text and refused separately omitted, truncated and
  modified text. The test requested zero model turns.
- The retained 654-entry qualification is an exact historical result. Its
  nine successful tests are bound to that profile's source manifest and
  wheel. All 654 resource IDs also exist in the 840-entry manifest. Current
  coverage uses the 840-entry installed rules, automation, ownership, paging,
  stale decision and drift tests. The older source-bound suite remains outside
  the current runner's denominator. Its result qualifies the historical
  artifact, including the asset-drift and guarded external-read fixtures.
- Available native telemetry attributes whole-session measurements to the
  observed project and recorded client. Independent result checks remain
  separate from completion markers. Public distribution, other platforms,
  provider billing and unobserved managed profiles have separate evidence.

### Local qualification decisions

The eight local passes below retain the original behavior criteria within the
specified macOS entry points. The existing UCF-065 and UCF-068 macOS passes remain
in force. The formal overall status has separate evidence requirements.

| Capability | Verified local macOS contract |
| --- | --- |
| UCF-006 | Versioned MCP response, rejection before invalid invocation, separate callback error and successful follow-up over native App Server. |
| UCF-011 | Supported versioned local bundle accepts pinned original resources and rejects unknown fields, extra scripts and executable resources. |
| UCF-012 | Local metadata rejects invalid names, paths, insufficient provenance and incompatible schemas. |
| UCF-019 | Native read-only boundary and trusted local explicit grants cover default denial, scope, revocation and untrusted instruction data. |
| UCF-052 | Positive exact received native text and independent verification of missing, reordered, truncated, modified and hash-only evidence. The verified transport scope leaves model consumption unknown. |
| UCF-053 | Exact FILE and Git snapshots bind claimed repository, revision, path, object and bytes. Drift and wrong identity are rejected. |
| UCF-056 | Passive native logs report observed totals, input, cache, output and timing with scope and unknowns. Cost estimates retain their estimate status. |
| UCF-069 | A fresh process recovered only its own cited facts. Peer access, foreign roots and mismatched state identity were denied by installed-code tests. |

UCF-001 retains separate writable and interactive evidence. UCF-010, UCF-044
and UCF-051 retain unresolved effective native configuration and precedence
outside the observed fixtures. UCF-043 distinguishes PARTIAL, BLOCKED and
NOT_RUN outcomes. UCF-043 and UCF-060 gained an isolated trial on a development
build. UCF-059 retains journal coverage limits across optional operations.
UCF-067 retains external rights and distribution limits. The independent automated review included the
batch ceiling fallback, exact installed gates and original local criteria.

## Optional local order

All 36 remain opt-in or context-dependent. This ordering revisits the accepted
triage without increasing the library or introducing new dispatch infrastructure.

| Priority | Capabilities and useful boundaries |
| --- | --- |
| Reversible and verifiable changes | **007** preserve exact before/after evidence for owned changes. **020** reuse scoped approval until identity or effect changes. **033** prefer deterministic case checks. **045** report minimal sanitized evidence. **085** distinguish observed effects from an assistant's assertion. |
| Memory and continuity | **009** retrieve only relevant cited facts. **024** use scoped checkpoints on interruption. **054** retain evidence and source identity. **055** reject stale entries on source change. **057** keep checkpoint publication atomic. **058** reconcile effects before resuming. |
| Measurement and lifecycle | **032** derive bounded passive operational traces. **066** verify exact update artifacts and preserve rollback. |
| On-demand context and interfaces | **008** obtain a structural map for a named source. **013** install only an explicitly chosen bundle. **014** offer existing recipes for recurring work. **015** use supported MCP clients. **016** export scoped local tools. **036** prefer bounded offline substitutes for regression. **046** preserve resource ceilings. **048** filter delegated context only when delegating. |
| On-demand coordination and quality | **023** use delegation for a justified independent scope. **050** evaluate specialist bundles against named cases. **070** use task objects for multi-step delivery. **071** cap optional workflows and competing writers. **076** apply owner-managed retention and derived-state invalidation. **082** deduplicate selected instructions. **083** check selected dependency compatibility. |
| Deferred by default | **022** graph execution adds coordination. **025** prefer native conversation history. **026** keep cited search until semantic retrieval demonstrates benefit. **028** prefer native conversation compaction; explicit framework compaction stays optional. **037** avoid default extension hooks. **042** expand agent interoperability only against an actual local use case. **077** a graph needs evidence beyond cited facts. **086** retain prior benchmark evidence and use passive observation for ordinary work. |

No whole-capability percentage is inferred here. The exact local evidence
updates the product register. Public distribution, additional platform
qualification and production integration remain separate.

## Isolated owner-attested task trial

One run on 20 December 2026 at 18:10 UTC used macOS arm64, retained
CPython 3.14.11, SQLite 3.54.0 and
`0.1.0a10.dev0+gf4cfce839df1` from source
[`f4cfce839df1`](https://github.com/AreXoN-Labs/arexon-ai-framework/commit/f4cfce839df1f8954ab880334959714d855d05e8).
A separate technical readiness review preceded the human operator's decision.
The operator personally checked the exact fixture output and criterion and
attested independently of the task author. The trusted local host issued the
approval for that observed task revision. Framework account authentication
was outside the trial.

| Check | Observed outcome |
| --- | --- |
| Review persistence | One human `VerificationResult` was recorded against the exact evidence. |
| Changed working copy | `DRIFT`. The task stayed `OBSERVED` at revision 3. Database bytes and generation 8 stayed identical. |
| Exact original bytes | Both criteria passed. Completion produced `VERIFIED` at revision 4 and advanced generation 8 to 9. |
| Reopen | The terminal task and its required human review were present. SQLite `quick_check` returned `ok`. |

The trusted host read the explicit fixture instructions. Native interactive
instruction discovery, standalone review issuance and other platforms were
outside this scope. No model was called. This trial adds local evidence for
UCF-043 and UCF-060. Their wider qualification remains PARTIAL.


## Local PI11.3 hybrid integration and runtime transition

The production-shaped macOS arm64 rehearsal used an original PI07
installation and a checked development build
`0.1.0a10.dev0+d52069f19fde8e343`. The admitted wheel SHA-256 is
`2c8ff116b6e9f95628e228588360deece4f4440bc010b0a3a7f7ab44cffcf877`.
The runtime transition used separately pinned delivery adapters. Both
interpreters were admitted independently. The selected interpreter reports
Python 3.14.11, SQLite 3.54.0 and working Zstandard support.

The rehearsal exercised the actual C09 updater, rollback and reupdate,
including running pre-switch MCP processes and a pinned rollback adapter.
Tested faults include process termination before and during publication and
a stale receipt at the start of the operation. Native Codex confirmed the
skill and the three tools in a synthetic, memory-enabled project. The local
deployed release and supported tool listing were checked without model turns.
The existing Dashboard refreshed through the desktop launcher, retained its
history index, and passed checks for its eight tabs and the project and date
filters. The [technical guide](../development/hybrid-qualification.md)
describes the scope of the transport, approval and fallback checks.

Retained PI11.2 evidence contains 1,037 passing regression cases, including
the verified 24-case C09 slice. The PI11.3 publication slice ran 91 focused
local tests. The stage changes no full product or public platform
qualification status. Physical power loss, session-only approvals, model
behavior after denial, and model task effectiveness remain unqualified.
