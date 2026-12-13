# Architecture and integration analysis

## Multiple implementation planes

```mermaid
flowchart TD
  Packs[Skills / agents / commands / rules] --> Host[Native AI host discovery]
  CLI[Node operator CLI] --> Manifests[Install and context manifests]
  Manifests --> Planner[Plan / apply / lifecycle state]
  Planner --> Guards[Ownership / containment / guarded writes]
  Guards --> Adapters[Native host destinations]
  Host --> Hooks[Profile-gated lifecycle dispatch]
  Hooks --> State[Session / memory / metrics state]
  CLI --> UI[Local operator interfaces]
  Rust[Rust control plane] --> RustState[Sessions / schedules / graph / remote execution]
  Python[Python provider layer] --> Providers[External model SDKs and local providers]
```

This is a source decomposition, not a claim that every edge was executed.

| Plane | Implementation and activation | Inputs/outputs and boundaries |
| --- | --- | --- |
| Instruction packs | 293 SKILL.md, 68 agent roles, 94 commands, 122 rule files; host discovery/selection | Prompt/task/context to guidance and requested artifacts; role/tools/model declarations are not OS permissions |
| Node CLI | 25 registered entries in [scripts/ecc.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/ecc.js#L9) | argv to script dispatch; install, profile, memory, status, diagnosis, repair, update, coordination and optional provider operations |
| Installer | 7 profiles, 38 modules; [scripts/lib/install/plan.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install/plan.js#L1) / [scripts/lib/install/apply.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install/apply.js#L1) | Manifest selection to explicit native destinations and install-state; user-owned files and changed destinations have guards |
| Hook runtime | [hooks/hooks.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/hooks/hooks.json#L1) / [scripts/hooks/run-with-flags.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/hooks/run-with-flags.js#L1) | Native event JSON to synchronous/asynchronous checks, diagnostics and memory/metrics effects; host owns event availability |
| Persistent Node state | [scripts/lib/state-store/index.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/state-store/index.js#L1) / [scripts/lib/memory-vault.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/memory-vault.js#L62) | sql.js-backed state plus file-based memory; multiple stores/projections, not a single universal database |
| Local interfaces | [scripts/lib/control-pane/server.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/control-pane/server.js#L179), [scripts/lib/plan-canvas/server.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/plan-canvas/server.js#L246), [ecc_dashboard.py](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/ecc_dashboard.py#L1) | HTTP snapshots/actions and planning surfaces; separate Python Tk GUI; local read/action grants need distinct review |
| Python provider layer | [src/llm/core/interface.py](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/src/llm/core/interface.py#L1), [src/llm/tools/executor.py](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/src/llm/tools/executor.py#L60) | Provider-neutral requests/results, registered callable tools, sync/async tool execution, bounded ReAct loop; caller controls tool authority |
| Rust control plane | [ecc2/src/main.rs](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/ecc2/src/main.rs#L111), [ecc2/src/session/manager.rs](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/ecc2/src/session/manager.rs#L1) | 72 CLI parser variants across command enums: delegation/assignment, inbox/coordination, worktrees/merge queues, schedules, remotes, migration, memory graph and OTel; not merely the older README scaffold |
| Optional AURA | [integrations/aura/README.md](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/integrations/aura/README.md#L3) | Explicit counterparty identifier to external trust verdict via GET; default gate blocks unknown, configurable failure policy; not payment execution |

The [component inventory](component-inventory.csv) retains per-source-unit symbols,
imports, activation/I/O/permission signals and candidate test locators. Rust enum
variants, Node dispatch entries and nested hooks are separately recorded in the
[functional matrix](functional-matrix.csv); one row per giant source file would
hide those surfaces. In-memory/provider SDK and Rust branches remain outside the
selected local JS execution scope.

## Context, memory, sessions and recovery

[scripts/lib/context-profiles.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profiles.js#L73) computes discovery metadata estimates
as UTF-8 bytes divided by four. It explicitly leaves native, wrapper and whole-scope
tokens unknown. Manual/suggest/auto are recorded selection intent; automatic task
routing is not implemented by that compiler ([scripts/lib/context-profiles.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profiles.js#L114)).
Native discovery probes call Codex app-server skills/list rather than proving all
instruction text was read ([scripts/lib/context-profile-native-discovery.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profile-native-discovery.js#L54)).

[scripts/lib/context-profile-store.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profile-store.js#L158) implements lock/recovery and
immutable generation/state/receipt publication. That is meaningful persistent
recovery logic, distinct from a chat checkpoint instruction. The file-based vault
uses project/team/user scopes, trusted roots, create-only saves and bounded scans
([scripts/lib/memory-vault.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/memory-vault.js#L32), [scripts/lib/memory-vault.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/memory-vault.js#L321)).
Session adapters and bridge files normalize different host records
([scripts/lib/session-adapters/registry.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/session-adapters/registry.js#L1), [scripts/lib/session-bridge.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/session-bridge.js#L55)).
Capture hooks/observer and continuous-learning skills are separate activation
surfaces: installing a prompt does not prove a running memory service or consent.

## Installation, updates and compatibility

Root npm package, OpenCode package and Pi core all declare 2.2.3, while Python and
Rust expose independent 0.1.0 manifests. The npm files whitelist excludes parts
of the repository; checkout presence does not imply published-package presence
([package.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/package.json#L55)). Pi is deliberately curated to 123 skills/24 commands;
its exclusions are substantive, not missing copies ([pi/core/CURATION.md](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/pi/core/CURATION.md#L3)).

The root runtime minimum is Node >=18, Python provider tooling requires >=3.11,
Rust uses its pinned toolchain manifest; shell/PowerShell entry points and optional
Git/tmux/browser/provider tools have separate prerequisites. The lint dependency's
Node engine is >=20.19/22.13/24 in the lock metadata: runtime minimum and development
toolchain compatibility must be distinguished. The upstream tested matrix includes
Windows/macOS/Linux and Node 18/20/22; this is not parity evidence for every adapter.

Native directories/configuration are present for Claude, Codex, Cursor, OpenCode,
Gemini, Kimi, Zed, Qwen, Hermes, OpenClaw, Adal, CodeBuddy, Trae, Kiro and others;
installer targets and native payload inventory are different sets. Inspect
[scripts/lib/install-targets/registry.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install-targets/registry.js#L1) and [scripts/lib/harness-capabilities.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/harness-capabilities.js#L1)
for declared support, then qualify actual installed-client versions separately.
No adapter was installed or enabled in this audit.

Auto-update performs Git fetch and fast-forward pull before replaying recorded
install requests ([scripts/auto-update.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/auto-update.js#L275)). It is a real mutation path,
not a read-only upgrade report or immutable-version guarantee. Future adaptation
should separate update discovery, source verification, approval and rollback.

## Additional executable resources

The ledger includes every non-test component source unit, including 124 skill
resources, 42 executable adapter resources, 116 Docker/evaluation source files,
examples and the JS test runner. These remain multi-level artifact records, not
independent end-user feature counts.

TasteForge is a separate Python CLI distribution under
[skills/taste-application/scripts/pyproject.toml](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/skills/taste-application/scripts/pyproject.toml#L6).
Its [CLI](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/skills/taste-application/scripts/tasteforge/cli.py#L146)
declares provenance, inspect, validate, interview, distill, apply, export and
multimodal operations. It consumes local media/reference/brief/workflow data and
produces inspection, validation, provenance and export artifacts. The
[README](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/skills/taste-application/scripts/tasteforge/README.md#L34)
refuses live provider submission and states ffprobe/ffmpeg requirements for local
multimodal inspection. Media-service credentials/downloads/rendering are not
implied by a packaged skill. Archive-lineage statements in its provenance module
are upstream assertions, not auditor-verified rights/history. No live/media
operation was executed in this audit.

Continuous-learning-v2 has five executable resource files, separately accounted
from its prompt. The [Instinct CLI](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/skills/continuous-learning-v2/scripts/instinct-cli.py#L2208)
declares ten argparse entries: status, import, export, evolve, promote, projects,
delete, merge, gc and prune. These are learned-state mutation/inspection surfaces;
main creates global directories before argument parsing, so even --help is not a
read-only qualification probe. Observer/capture authorization, privacy, conflict
handling and recovery need separate execution evidence. No invocation occurred.

The executable OpenCode modules are adapter/plugin/tool source, requiring their
TypeScript build and peer plugin API. A checked-in source export is distinct from
the generated dist payload and successful host loading
([entry exports](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/.opencode/plugins/index.ts#L1)).
Docker context-profile and installer fixtures have explicit model/environment
prerequisites. Discovery and offline fixture probes cannot establish model task
outcomes, token savings or production parity. Their source units and input/output
signals are included, but Docker/model execution remains NOT_RUN.
