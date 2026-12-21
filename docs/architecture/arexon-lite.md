# Why AreXoN Lite

AreXoN Lite gives a native Codex session focused, project-scoped support.
Codex owns the task, tool execution, approvals, sandbox, native instruction
discovery and conversation. AreXoN supplies local guidance, optional
source-cited memory and passive evidence. The [public status record](../reports/public-status.md)
identifies the published package, the controlled local a10 installation and
the reviewed Lite development source.

## Why the execution path changed

The earlier AreXoN workflow exposed more of its preparation to the model.
In the recorded benchmark, a typical treatment could browse catalog domains,
inspect candidates, initialize guidance, bind a choice, prepare a packet and
read its frames. The 27 retained trials showed that catalog and preparation
work was the largest observed difference in tool activity. Across nine
sessions per arm, the earlier implementation made 148 such calls, compared
with 21 in the measured ECC configuration. Common instruction work was
similar across all three arms. The extended behavioral probes passed in
3/9 Codex, 4/9 ECC and 4/9 earlier AreXoN trials. [Baseline comparison](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/observed-client-comparison.md) · [Trace analysis](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md#what-consumed-resources)

Lite moves bounded routing and selection into deterministic local code.
The default keeps preparation to the needs of the current task. Native
execution and project rules stay in force throughout.

Lite reduces execution overhead rather than available capabilities. The reviewed
build retains the resource library and explicit routes for expanded guidance.
See the [capability disposition and exceptions](codex-ecc-lite-comparison.md#capability-disposition)
for operations moved out of the default path and limits of the installed channels.

## Implemented architecture

```mermaid
flowchart LR
    User[Task in Codex] --> Codex[Native Codex execution]
    Codex --> Project[Project files and native tools]
    Codex -. optional request .-> Lite[AreXoN Lite local support]
    Lite --> Catalog[Required rules and selected resources]
    Lite -. opt-in .-> Memory[Source-cited project memory]
    Catalog -. bounded guidance .-> Codex
    Codex --> Logs[Native session evidence]
    Logs --> Monitor[Passive local monitor]
```

| Component | Implemented behavior |
| --- | --- |
| Native execution | Codex runs the task through its normal client and tools. AreXoN uses a trusted project-local MCP endpoint or an explicit local handoff for optional support. |
| Catalog and context | The local library has 840 resources. The selector uses the task and affected paths to route requests through LIGHT, SMART or DEEP and renders required rules with a bounded selection of optional guidance. The default helper considers up to one optional skill root. Broader advisory selection can be requested explicitly. |
| Skills, agents and reviews | Skills supply scoped guidance. The default packet launches no agent. Native delegation and reviews are available for work with a concrete need. Mandatory project reviews retain their original scope. |
| Project memory | The optional store records explicitly supplied facts with source references. Targeted recall or search rechecks the relevant source bytes and suppresses stale facts. Affected descendants can be invalidated when their sources change. |
| Telemetry | The monitor reads bounded native logs and distinguishes configuration availability from observed use. Child sessions and overlapping counters keep their own scope. Absent or partial measurements remain explicit. |
| Failure isolation | Optional support can return an error or be unavailable. The project still has a direct native Codex path. An incomplete required packet cannot be presented as complete and a failed optional step does not authorize an automatic retry of the native task. |

Integrity checks can read installed library files independently of how many
resources the model sees. Local context bytes and native session tokens are
different measurements. [Lite integration and monitor](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/development/daily-codex.md) · [Project configuration](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/user/codex-project.md)

## Architecture comparison

| Configuration | Ownership and scope |
| --- | --- |
| Native Codex | The client owns instructions, execution and available native tools. Project guidance can be supplied through the client's own mechanisms. |
| Codex with AreXoN Lite | Codex retains the same ownership. AreXoN offers project-scoped local selection, a bounded text packet, optional source freshness checks and passive session evidence. |
| Codex with ECC or another orchestration system | The selected configuration may coordinate multiple workflows, skills, hooks or agents. The benchmark used a pinned task-scoped ECC 2.2.3 configuration and a small reading treatment. Its results describe those runs. |

Feature differences depend on the enabled configuration. The comparison
applies to the named components and recorded configuration. [Detailed technical comparison](codex-ecc-lite-comparison.md) · [Pinned comparison configuration](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md#native-project-continuity-benchmark)

## Verified behavior

- Interactive Codex CLI 0.179.0 on macOS connected to the project-local
  endpoint, and the session evidence recorded a real support invocation.
- A separate App Server check received complete original mandatory text in
  order. Missing, truncated and changed text was rejected in the verified
  receipt path. The observation establishes the text received by the client.
- Local tests verified the 840-resource catalog's integrity and source-scoped
  freshness, including affected and unaffected facts after a source changed.
- A controlled interactive Codex task requested the optional memory tool.
  The native trace recorded the exact response received by the model. The
  final answer cited the current source and identified the superseded fact as
  stale. [Controlled memory proof](../reports/lite-three-arm-pilot.md#controlled-cited-memory-proof)
- A native App Server check opened a thread while the optional endpoint was
  unavailable. Passive observation was exercised on actual retained session
  logs without requesting a model turn.

The [local qualification report](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/sm01-local-qualification.md)
records the observed entry points, artifacts and open criteria.

## Optimization goals

Keep mandatory instruction delivery complete. Reduce redundant catalog and
source reads, repeated preparation and unnecessary workflow steps. Check
whether these changes improve time, token use and outcomes across comparable
tasks and longer sessions. Preserve memory provenance and the option to
resume work with current project sources.

## Observed performance

The earlier architecture used more parent tokens in all nine matched trios.
The median paired increase was 246.67% over native Codex and 190.06% over the
pinned ECC treatment. Those observations motivated the redesign.

The later nine-run Lite screen had mixed results and missed its predefined
parity threshold. In a separate three-session continuity fixture, all three
arms passed 20/20 fixed checks. One sequence per arm produced these totals.

| Configuration | Parent tokens | Metered seconds |
| --- | ---: | ---: |
| Native Codex | 2,412,545 | 409.752 |
| Codex with ECC | 2,446,120 | 429.026 |
| Codex with AreXoN Lite | 2,713,757 | 447.474 |

These historical results do not establish an overall time, token or quality
advantage. The continuity comparison did not resolve child-ledger overlap
and had a lower bound for first-session preparation. [Baseline](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/observed-client-comparison.md) · [Lite decision screen](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md#arexon-lite-decision-benchmark) · [Continuity measurements](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/2e8c49b8d1fa874731062eb92165c8d2046a335a/docs/reports/execution-efficiency.md#native-project-continuity-benchmark)

In the bounded local selector checks, a simple repair moved from SMART to
LIGHT and its MCP text fell from 9,310 to 7,324 bytes. It retained the same
six required frames. Larger requests still selected SMART or DEEP. These
are packet-level results. The screen without an MCP invocation cannot
measure savings from that packet. [Local packet measurements](../reports/lite-three-arm-pilot.md#offline-candidate-comparison)

## Current limitations

Effective MCP registration depends on client version, project trust and
configuration. Effective client precedence, desktop GUI behavior and model
adherence are unobserved outside their checked fixtures. Source freshness
establishes correspondence to the cited bytes and cannot establish the truth
of a stored decision. Passive client metrics cannot in general attribute
cost to individual support components or provider billing. Public Lite
distribution and broader platform qualification require separate evidence.
[Current qualifications and published packages](../reports/public-status.md) · [Component efficiency evidence](../reports/lite-efficiency-evidence.md) · [Public delivery checklist](../planning/lite-public-delivery.md)
