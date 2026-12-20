# Native Codex, ECC and AreXoN Lite

This technical comparison addresses the same use case in each column, working
in an existing software project through Codex. ECC and AreXoN are additional
configurations of that client in the comparisons below. The observations give
scope and qualification for particular setups. Where comparable evidence is
missing, the applicable capability or outcome remains unknown.

## Compared versions

- **Native Codex.** CLI 0.179.0 for the retained macOS qualification. The CLI
  source and the current configuration reference are separate evidence. The
  latter describes supported interfaces and can change. [CLI source](https://github.com/openai/codex/tree/rust-v0.179.0) · [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-basic)
- **Codex with ECC.** ECC 2.2.3 at `c05b2d6614f62f6db0047669aa4eefb223d478f9`
  for the reviewed source inventory. The benchmarks used their recorded,
  task-scoped treatment. Read the upstream setup for its separate plugin and
  managed installation paths. [ECC source](https://github.com/affaan-m/ECC/tree/c05b2d6614f62f6db0047669aa4eefb223d478f9)
- **Codex with AreXoN Lite.** Retained macOS arm64 installation `0.1.0a9`,
  source assessment `2e8c49b`, and scoped BP01–BP04 hosted results on development
  `734d93f`. Windows lacked full source and inventory coverage in that run.
  GitHub Alpha 3 is the public package and predates Lite. [Version and verification record](../reports/public-status.md) · [Hosted development results](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50643390613)

## Technical comparison

| Area | Native Codex | Codex with ECC 2.2.3 | Codex with AreXoN Lite |
| --- | --- | --- | --- |
| Execution and overhead | The native client owns model calls, the conversation, approvals and tool execution. | Adds guidance and workflow facilities. Overhead depends on the enabled content, hooks and client configuration. | Uses the same native execution and approvals. Optional routing and selection run locally, and ordinary work can proceed when AreXoN is unavailable. |
| Resources and context | Supports project instructions and skills through native discovery. The native inventory and context size depend on configuration. | Provides skills, agents, commands and workflow material. The activated inventory depends on the installation and harness. | The verified Lite artifact contains 840 original resources. It supplies mandatory guidance and selects optional context for the current task. LIGHT, SMART and DEEP remain available with expanded support on request. |
| Specialists, hooks and orchestration | The client exposes native skill and agent controls. Availability depends on client version and settings. | Provides specialist and orchestration material with harness-specific hooks and trust controls. The measured treatment enables only its recorded subset. | Native agents and independent reviews remain available on demand. The default packet launches no agent. Required project reviews still apply. |
| Memory and source verification | Retains conversations and supports native project configuration. A comparable source-cited decision freshness check was unobserved in the control. | Publishes memory and continuity mechanisms. The pinned treatment does not establish a general guarantee of source freshness under every configuration. | Optional cited memory checks relevant source bytes on recall, invalidates affected facts on drift, and bounds retrieval. Matching bytes establish provenance, while a decision's truth needs its own evidence. |
| Project isolation and management | The client applies project trust, workspace configuration and its native sandbox and permissions. | Supports harness-specific and installation-specific scope. Codex retains its own trust decision in the Codex setup. | Uses explicit project registration or a process-scoped connection. Reviewed local fixtures covered separate project memory and cross-project denial. Native trust and approvals remain Codex-owned. |
| Telemetry and fault behavior | Client evidence and native recovery depend on the version and available observations. | Some components have their own diagnostics. Failure isolation for the complete product was outside the measured treatment. | Passively observes available native records and keeps parent and child scopes separate. A missing optional endpoint leaves a native path. Missing measurements remain unknown. |
| Setup, versions and distribution | Upstream CLI installation and updates have their own platform and client requirements. | Upstream provides versioned packages and harness-specific setup. Its package availability and declarations remain separate from this fixture's qualification. | Local macOS versioned install, update, rollback and uninstall were exercised. The public Alpha 3 package, the a9 installation and a10 development builds are distinct. Linux and Windows hosted checks qualify only their stated scope. Public Lite installers and signing remain open. |
| Maturity | An independently developed native client with separately versioned surfaces. | An independently maintained integration toolkit with a versioned upstream release. | Alpha development with retained macOS acceptance in a bounded scope. Broader product and public-distribution qualification are separate. |

The [87-capability register and 104-area matrix](../reports/public-status.md#capability-register-and-qualification)
contain the row-level evidence and unknowns. The [efficiency evidence index](../reports/lite-efficiency-evidence.md)
records measured component costs and the limits of attribution.

## Capability disposition

The reviewed 840-resource artifact retains skills, agents, commands, rules,
procedures, templates and workflows. Lite keeps native execution, mandatory
guidance and explicit access to expanded support. It moves the earlier manual
catalog browsing and routine preparation out of ordinary execution. Local
bounded selection replaces that preparation, while explicit catalog queries
and more extensive guidance remain available when warranted.

Project memory, specialist delegation, independent review, checkpoints and
stateful workflows remain scoped operations. Native task execution uses the
client's existing mechanisms, including native conversation resume. A trusted
completion still needs its own evidence and authority. The architecture does
not promise feature-for-feature equivalence across versions, clients or hosts.
Public Alpha 3 predates Lite, some daily integration paths are only verified
on macOS, and public signed Lite packages are pending. [Architecture and limits](arexon-lite.md#current-limitations) · [Delivery checklist](../planning/lite-public-delivery.md)

## Quality, tokens and time

The historical 27-slot baseline compared three configurations under declared
conditions and records replacement attempts and exclusions. Its AreXoN arm
used the earlier architecture. The later Lite screen had mixed outcomes and
missed its predefined parity threshold. In the separate continuity fixture,
one three-session sequence per configuration passed 20 of 20 fixed checks.

| Historical continuity configuration | Parent tokens | Metered seconds |
| --- | ---: | ---: |
| Native Codex | 2,412,545 | 409.752 |
| Codex with ECC | 2,446,120 | 429.026 |
| Codex with AreXoN Lite | 2,713,757 | 447.474 |

Parent totals cover these sessions only. Child overlap was unresolved. Metered
time includes observed preparation and save costs. Timing was consistent only
after first-session setup, so the first-session figures are lower bounds.
Independent grading time is outside the measurement. Equal
scores on the fixed checks leave wider quality unmeasured. These results
provide no basis for ranking current versions across arbitrary tasks.
[Historical matched trial record](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/observed-client-comparison.md) · [Lite screen and continuity fixture](arexon-lite.md#observed-performance)

## Publication method and names

The editorial checks on 20 December 2026 follow the same-purpose and objectively verifiable
comparison criteria in § 6 UWG and Article 4 of Directive 2006/114/EC.
Reported outcomes use stated versions, comparable configurations, defined
metrics and linked evidence. The presentation avoids misleading omission,
disparagement, confusion, unfair use of reputation and claims of imitation.
The directive also addresses designations of origin where relevant. These
checks describe how this page was prepared. Applicability and legal outcomes
depend on the publication and its context. [German UWG § 6](https://www.gesetze-im-internet.de/uwg_2004/__6.html) · [Official Journal, Directive 2006/114/EC](https://eur-lex.europa.eu/LexUriServ/LexUriServ.do?uri=OJ:L:2006:376:0021:0027:EN:PDF)

The names identify the compared projects. AreXoN Labs publishes this independent
comparison and claims no affiliation, sponsorship, authorization or endorsement
from OpenAI or ECC. The comparison uses text identifiers only. The Codex CLI
source carries Apache-2.0 and the ECC 2.2.3 source carries MIT. Their source
licenses and any applicable brand permissions are separate. This page links to
upstream material and redistributes neither project's assets. [Codex CLI license](https://github.com/openai/codex/blob/rust-v0.179.0/LICENSE) · [ECC license](https://github.com/affaan-m/ECC/blob/v2.2.3/LICENSE) · [OpenAI brand guidelines](https://openai.com/brand/)
