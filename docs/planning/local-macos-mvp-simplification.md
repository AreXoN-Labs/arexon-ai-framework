# SM-01 — trusted local macOS development and assisted MVP

Status: **ACCEPTED S1–S8 for trusted local DEV/MVP; bounded implementation and native pilot executed; comparison remains blocked**.
Owner acceptance: 2026-12-14. This is the effective bounded local amendment.
This changes Framework-owned qualification requirements, not macOS/Codex security,
instruction hierarchy, permissions, managed settings or previously denied actions.
It supersedes the proposed support-dependent/remote/VM path for this local slice.

## Threat model and controls retained

Trusted reviewed Framework code runs on the owner's existing MacBook using the
retained CPython3.14.11 runtime and current platform permissions. Skills, agent
descriptions, instructions and model proposals remain inert untrusted data.
Executing untrusted third-party code, hostile native plugins, automatic updates,
other projects and public distribution are outside this profile.

Keep platform sandbox/approvals/TCC/SIP and existing OS account controls unchanged.
Keep C02 explicit project/resource/action grants, no grants from imported JSON,
C03 path/link/drift checks, exact instruction bytes/manifests, C06 atomic metadata
transactions/CAS/backup verification, and C09 artifact/ownership/collision checks.
Keep `-I -S`, the retained runtime, current patch/SQLite floors, original197tests,
all87capabilities, all11limitations and frozen selector. Never delete modified or
unrelated files, expose credentials, install dependencies implicitly, infer tokens
from bytes, or turn a required failed/skipped test into PASS.

## Accepted requirement changes

| ID | Framework requirement to simplify | Concrete risk and retained mitigation | Consequence |
| --- | --- | --- | --- |
| S1 | Do not require a second custom Seatbelt wrapper for trusted local development/MVP when the existing Codex permission boundary admits the operation | The extra wrapper is a project requirement; its startup failed before Python. Keep the platform boundary and C02/C03 checks. Standard workspace permissions do not prove all personal-file reads or arbitrary native process trees are confined. Only reviewed own code/data are admitted. | No extra `sandbox-exec`, VM, second machine or independent daemon is required. This is not a diagnosis of the old denial or proof a new command will succeed. |
| S2 | Drop stat-only ancestor traversal and universal other-home denial as additional **project admission tests** for this trusted local profile | Broader ambient read exposure remains possible under platform policy. Restrict Framework reads to explicit roots/operations; use owned canaries for negative tests. Do not run untrusted code or open credentials. | No platform rule is removed/widened. No claim of kernel-enforced protection against malicious same-user code. Stronger confinement remains necessary if untrusted execution is later introduced. |
| S3 | Admit the already retained, owner-trusted runtime for local use without waiting for PBS or full independent vendor/loader/backport certification | Local reference hashes establish identity, not cryptographic source truth. Preserve runtime/artifact checks and floors; record unresolved provenance. Authenticate any newly acquired executable before use; actual local-use rights remain required. | FS-P03-B and unresolved provenance remain open; only redistribution-specific obligations are deferred to release scope; do not rebuild or switch SQLite. |
| S4 | Qualify macOS arm64 independently from Linux/Windows and public distribution | A macOS pass says nothing about unsupported OS/backends. Preserve every limitation and platform cell. | Local macOS use can pass its explicit profile; Windows handles, unavailable Python cells and hosted stock SQLite remain separate. Even Stable support is gated per platform actually advertised. |
| S5 | Replace whole-machine native-client inventory as a local-use prerequisite with declared active client/model/tool/instruction settings and observed project inputs | Unknown ambient behavior can affect context and comparisons. Keep mandatory effective instructions and permissions; do not claim complete discovery/configuration attestation when unavailable. | Permit an explicitly assisted CLI/Codex workflow without claiming universal native integration, automatic instruction use or ECC parity. A matched comparison still needs equivalent observed conditions. |
| S6 | Use small risk-based test profiles instead of every release/platform/security experiment before each local run | Omitted relevant tests can hide regressions. All197source tests plus installed BP04/BP01–03 regression and actual changed-flow negatives remain mandatory for the first local candidate; later repeat only affected checks. | Keep required SKIP/BLOCKED/PARTIAL/NOT_RUN nonpassing. Predeclare genuine platform N/A. Public supply-chain, power-loss, other-OS and future-feature tests retain their separate statuses. |
| S7 | Allow an initial real quality/time benchmark before complete native token telemetry | It cannot establish token efficiency or total token cost. Include selection/preparation in measured wall time; missing actual input/output/cache/child counters stay UNAVAILABLE. | Keep the27real trial design; add a separately approved quality/time-only reporting scope. Full token/cost comparison remains PARTIAL/NOT_RUN until real counters reconcile. |
| S8 | Retain hybrid selection as an owner-accepted **assisted candidate** while formal selection quality is PARTIAL | Model omissions/extras remain possible. Use explicit mandatory roots, existing uncertainty stops and ordinary pilot/output review; no new approval dialog for every selection. Mandatory dependency/integrity guards remain. | Do not lower95%exact-stage/100%required-recall criteria, tune to old answers or promote previous37/40toPASS. Candidate usability and formal quality are separate. |

The owner explicitly accepted S1–S8 for trusted local DEV/MVP. Acceptance cannot
authorize a platform-denied operation, escalation or a fallback through another
executor. A new accepted local profile uses a separately reviewed execution
plan; historical denied commands remain closed and are not automatically replayed.
Any Codex tool execution must retain its effective platform sandbox and approval
policy; this proposal never authorizes `require_escalated` or full access.

## Three qualification levels

- **DEV-LOCAL:** trusted source authoring,197reference methods and relevant new
  tests; existing platform permissions. No installed/native/client qualification
  follows from source tests. No blanket machine inventory or multi-OS prerequisite.
- **MVP-MACOS-ASSISTED:** exact candidate wheel/runtime/source, explicit project
  root, installed lifecycle and BP04/BP01–03 regression, actual FILE/context/page/
  metadata-state/cache flow, independent review and one real project pilot. Evidence
  distinguishes emitted bytes, complete client read, permission and use. This is a
  bounded local profile, not full original UCF/BP08 or public release acceptance.
- **STABLE-PUBLIC:** authenticate shipped artifacts, license/notices for actual
  payload, safe updates/rollback and documented recovery, reproducible supported
  configurations and all promised platform/client/security criteria. Broader
  plugin/native execution needs an adequate stronger boundary. Qualify only support
  actually advertised; do not promise Linux/Windows or all87planned capabilities.

## Authorized implementation package

1. Add the accepted project qualification profile and applicability list to the
   existing runners/aggregator. Keep original profiles and historical results.
   Do not edit Codex or macOS configuration or the instruction-acquisition gate.
2. Propagate the existing `bp05` payload profile through build/test/install wrappers.
   They currently default to BP04; candidate packaging alone is not an executable
   BP05 installed-test route. Keep the existing backend, C09 bootstrap and runtime.
3. Compose a minimal trusted local operator from C09/C02/C03/ProjectHost and
   HybridCLIHost. It supplies explicit owned roots/data; does not install hooks,
   load executable skill resources or make additional mandatory model API calls.
   This remaining glue is implementation work, not something isolation removal
   silently completes. Freeze the selector and keep the original CLI defaults.
4. In a new owned test directory, run197source methods, candidate build/lifecycle,
   all52BP04cases and full BP01–03 regression with predeclared applicability;
   then actual BP05 FILE/metadata-state/CLI/client-page/cache tests and negatives.
   Use current allowed tool execution only. If the platform refuses, stop that
   operation; no alternate channel, permission change or unsandboxed retry.
5. Pilot one bounded usage-note task in this repository. Require original-page
   delivery/read evidence and independent output review. Preserve state/runtime
   baselines; no unrelated project or global installation changes.
6. Run the existing27A/B/Ctrials only with equivalent observed model/reasoning,
   permissions, mandatory instructions, fixtures and clean conversations. Capture
   actual quality/time/errors/corrections and all preparation time. Keep unknown
   tokens/configuration/child coverage explicit and restrict claims accordingly.

No support response is a prerequisite for this proposal or independent development.
This amendment does not itself change accounts, daemons, VMs, runtimes or global security settings. Actual local candidate implementation/results are in [SM-01 execution](../reports/sm-01-local-mvp.md).
Small source/wheel/evidence work reuses existing tools; no full repository/runtime
copies. Existing resource safeguards still apply. The obsolete iMac/SSH/Tailscale
and VM investigations are stopped; no connection or qualification action occurred.

## Effective specification amendment

Limit the amendment to local trusted scopes in [implementation readiness](../specification/stage-05/implementation-readiness.md),
[installation](../specification/stage-05/installation-specification.md),
[native client admission](../specification/stage-05/codex-adapter-specification.md),
[benchmark admission](../specification/stage-05/benchmark-protocol.md) and
[the current pilot guide](../development/macos-pilot.md). Preserve their stronger
public/untrusted scopes and original acceptance history. Do not rewrite the11limit
records as closed. No BP06, publication or PR11 merge is authorized.

[Codex permissions](https://learn.chatgpt.com/docs/permissions) document platform
filesystem/network controls and macOS Seatbelt enforcement. Reuse the effective
current configuration; do not mix legacy/new permission configuration or infer
effective session parameters from a config-file read. Python `-I -S` protects import
startup; it is not OS isolation. Application permission checks are likewise not a
substitute for containing malicious native code.
