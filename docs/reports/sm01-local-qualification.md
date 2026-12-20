# SM-01 local qualification and continuity

Scope is retained CPython 3.14.11 on macOS arm64, native Codex CLI 0.179.0,
and trusted local work. The accepted 0.1.0a6 installation and the checked
development payload are separate. See the [accepted daily qualification](daily-codex-qualification.md),
[full capability register](capability-progress.md), [native-client contract](../architecture/system-design/system-architecture.md#governing-contract-for-native-clients)
and [operator guide](../user/codex-project.md#disconnect-and-recover). The full
acceptance criteria remain in the [unified catalog](../research/unified-capabilities/capability-catalog.json).
Open criteria below define a narrower repeatable claim for the local product
and identify its remaining gaps.

## 18 core capabilities

| Capability | Working scope | Executed evidence | Remaining gap and local acceptance condition |
| --- | --- | --- | --- |
| UCF-001 Task interface | Codex runs the task. AreXoN offers one optional support packet and opens native Codex if preparation fails. | Prior a6 interactive MCP fixture completed with 42. Startup regressions cover missing install, invalid selector or settings and no replay after native launch. | Exercise code and document tasks through the same command and independently verify invalid commands, denial and exit evidence. |
| UCF-006 Typed tool contracts | Closed C01 and MCP I/O plus a text support response and opt-in structured memory. | Prior local App Server negotiation and stdio tests of schema, cancellation and wire limits. | Verify success and distinct typed validation, denial and execution errors over each supported local entry point. |
| UCF-010 Discovery | Native Codex discovers project instructions and skills. AreXoN selects scoped local guidance. The registry resolves the nearest registered ancestor. | Prior trusted and untrusted native CLI checks, and registry nested-root regression. | Compare actual nested and overridden native discovery with the expected ordered sources across the local supported profiles. |
| UCF-011 Bundle manifests | Versioned manifest and packed inventory of 840 original resources. | Admitted daily-local inventory and packed integrity verification. Existing bundle pin, path and executable rejection tests. | Verify each supported local import route against the manifest and preserve provenance across an owned install and removal. |
| UCF-012 Skill metadata | Closed metadata validates paths, versions, kinds, references and pinned text. | Existing library/catalog regressions cover malformed or stale inputs, duplicate aliases and incompatible selections. | Exercise malformed license/provenance and version cases through supported operator commands. Metadata validation has no task-quality implication. |
| UCF-019 Permission policy | The local host evaluates exact framework grants and denies missing authority. Codex retains its native approvals and sandbox. | Earlier BP02 explicit grant, wrong scope, revoked grant and untrusted instruction cases. This change tests startup and callback failure isolation. | Verify denials in each remaining supported local write path and confirm scope in the corresponding operator-visible receipts. |
| UCF-043 Completion gates | Exact checked artifacts, durable verification results and generation-linked task decisions are available on demand. | Earlier installed BP06 exact checks and tests of cancellation with potential effects. | The operator interface needs an end-to-end record covering missing, stale and failed required evidence plus a reviewed completion. |
| UCF-044 Configuration trust | Native trust is observed separately. Optional session consent binds its launcher and installation. The framework owns only its managed project MCP block. | Prior native trust and byte-preservation cases. Current tests cover a missing receipt at launch, unavailable registry and controlled OFF. | Verify exact binding across the supported activation, native discovery and upgrade paths. |
| UCF-051 Instruction hierarchy | Native precedence is inherited. Within its own guidance AreXoN delivers prerequisites before dependants, and deduplicates aliases. | Synthetic rule regression checks priority among ready rules, prerequisites and unique mandatory bodies. | Compare consumed order with expected precedence in a representative nested native project with recorded conflicts. |
| UCF-052 Complete delivery | Exact ordered text receipt checks each selected frame and required rule, with an explicit client-observation boundary. Larger context delivery has bounded pagination. | Native a6 tool fixture returned an observed 7,582-byte text response. Current regression rejects edited frame content and covers continuation. | Native observation is still needed for more local profiles, including truncation and output cutoff. Receipt creation alone does not establish consumption. |
| UCF-053 Source snapshots | FILE reads and cited memory bind current file bytes. Git preview uses immutable commit/object IDs. | Existing FILE/Git mismatch, binary and path regressions and explicit cited-memory tests. | Exercise cross-revision, replaced-source and large single-file limits through the supported local adapters. |
| UCF-056 Token telemetry | Passive native-log reader preserves cache inputs, outputs, timing, zero and UNKNOWN. Auxiliary review is separate from main totals. | Prior bounded a6 read-only trial measured 218,886 parent-session tokens and 51.391 seconds. Local rollup tests preserve missing or conflicting counters. | Claim only supported observed native counters. Billing, overlapping auxiliary tokens and incomplete logs remain unresolved. |
| UCF-059 Operation journal | Project configuration changes return an exact ID. Read-only evidence compares recorded before/after pins and current bytes, and flags pending or drifted effects. | Reopen, pending receipt, altered target and explicit target scope regressions. | General evidence export and linkage across task, actor, limits and all optional operations remain open. |
| UCF-060 Independent review | Optional independent review binds the reviewed version. Deterministic local verification and its persisted result remain available. | Prior independent PR 18 review and installed verification. This change received a separate read-only review of the affected boundaries. | Verify distinct identities, content-drift invalidation and owner-supplied attestation through the supported operator path. |
| UCF-065 Lifecycle | Exact C09 install, owned update and rollback, reversible project enable/disable and uninstall. | Prior a5-to-a6 switch, rollback and cleanup; isolated retained-runtime install of the development candidate. | Test any further version migration with the exact installed artifacts. Vendor-runtime installation, signing and public macOS distribution have a separate decision and scope. |
| UCF-067 Rights intake | Verifies the admitted MIT original inventory and each of 840 packed resources. | Local rights command and exact payload controls. Existing authenticated vendor intake is separate evidence. | External resources, data, models and redistribution rights need independent rights analysis. |
| UCF-068 Privacy | Exact outgoing Git content and history scanner with bounded literal-path partitioning. | Earlier BP07 and current Git privacy tests cover intermediate-only artifacts and unusual paths. | Manual review of the exact destination and remaining scanner limits is required for every publication. |
| UCF-069 Workspace and state | Canonical roots, explicit integration choice, per-project state and cited memory. Session disable revokes further support calls after the state is persisted. | Registry tests cover nearest-root discovery, disabled tool callbacks, no-write scope and native config rollback. | Complete additional project pilots when active work has ended. A loaded native server can require same-thread resume. If an OFF write cannot persist under the workspace's storage policy, use native resume without the server for that conversation. |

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
The accepted installed a6 remains the rollout baseline. The new checkpoint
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
