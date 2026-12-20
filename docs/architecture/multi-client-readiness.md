# Multi-client readiness assessment

Status **research only**. Reviewed on 20 December 2026 against AreXoN source
`ca9774bae3607324b57448fa8c470a531d86b34e`, retained Codex CLI 0.179.0 evidence,
and the dated official Claude Code references below. Claude Code was not
installed, connected or exercised. Compatibility observations describe source
and documented interfaces. The first public Lite release remains Codex-first.

## Existing boundaries

| Area and observed source | Disposition for a second client |
| --- | --- |
| `src/arexon/contracts/validation.py`, `policies/__init__.py: TrustedOperation`, `workflows/operations.py: OwnedChanges` | Reuse the records, default-deny policies, exact ownership checks and operations. Each client host supplies its own authority and source ceiling. |
| `src/arexon/library/packed.py: PackedLibrary`, `extensions/catalog.py: GuidanceCatalog`, `library/rule_management.py: RuleManager` | Reuse the single digest-pinned library, dependency checks and local filtering. The renderer and native skill/agent declarations are client boundaries. |
| `tools/task_support.py: route, shortlist, prepare` and `tools/daily.py: rule_selection, startup_support` | Reuse local selection and bounded original instructions. Expose a small host-facing composition seam only when needed. The rendered workflow contains Codex-specific advice. LIGHT, SMART and DEEP are an automatic classification with an optional minimum; an override does not force a downgrade. |
| `src/arexon/cli/mcp.py: MCPServer, RegisteredTool, serve_stdio`, `tools/codex_project.py: lite_server` | Reuse bounded stdio protocol handling and schemas. The current composition has Codex wording and a Codex-named registration. A functions-only MCP experiment can use existing code with memory disabled. No native skill advertisement is implemented. |
| `tools/codex_project.py: configure, inspect_registration`, `tools/project_registry.py: Registry, native_presence, launch_command`, `src/arexon/cli/host.py: NativeCodexRequests` | Codex-specific configuration, trust negotiation, launcher arguments and native requests stay in the Codex adapter. Keep their public behavior stable. Add an independent Claude registration and status path in a later stage. |
| `src/arexon/context/workspace_memory.py: WorkspaceMemory`, `tools/project_memory.py: open_memory`, `src/arexon/cli/services.py: ProjectServices.memory_tool` | Reuse the cited FILE memory contract with explicit identity, path ceilings and minimum privileges. The existing MCP memory tool includes write operations. A read-only second-client pilot requires a scoped surface that exposes only read callbacks. |
| `src/arexon/state/__init__.py: SQLiteBuild, ProjectStore`, `cli/recovery.py: ProjectRecovery`, `cli/task_state.py: TaskLedger`, `verification/__init__.py: TaskGate` | Reuse approved state storage, transactions and validation when explicitly requested. SQLite owns transactional task metadata, not the current workspace fact file. Trusted native observations and independent authority remain client-specific inputs. |
| `tools/session_monitor.py: read_native_header`, `tools/monitor_report.py: inspect_registered_logs, rollup, render`, `src/arexon/performance/accounting.py: UsageLedger` | Current discovery, log semantics and schema are Codex-bound. Keep that parser and add a separate Claude parser only against a qualified source. Reuse reporting and accounting only where event scope and metric definitions align. |
| `tools/lifecycle.py: preflight, install, uninstall`, `tools/update_candidate.py: CandidateUpdates`, `tools/macos_release.py` | Reuse verified package lifecycle, update journal and platform intake. Platform wrappers and independent client enrollment are new composition work. The current registry has one enrollment and pin per project. |

Claude Code documents stdio MCP and project-scoped configuration, with workspace
trust, server approval and managed constraints. A project cannot approve its
own server during initial trust. The documented direct `AGENTS.md` path requires
Claude Code 2.1.277 or later, and existing `CLAUDE.md` files, overrides and
managed policy can change what loads. Check actual precedence in each future
qualification fixture. Preserve existing files and use a supported import or
configuration when a shared instruction source is required. Do not copy the
full guidance into a hook. [MCP configuration](https://code.claude.com/docs/en/mcp) ·
[Project instructions and memory](https://code.claude.com/docs/en/memory) ·
[Settings precedence](https://code.claude.com/docs/en/settings) ·
[Permissions](https://code.claude.com/docs/en/permissions)

## Resource compatibility

The manifest `src/arexon/library/catalog-v2.json` contains 840 unique IDs. The
installed a9 integrity check verified 840 entries. The static audit grouped
all entries by `kind`, parsed the corresponding bodies in the eight declared
assets, and scanned for literal client names, `.codex/`, `CODEX_HOME`, Codex
CLI/App Server/MCP names, `.claude/`, Claude variables, and shell/import markers
at the start of a line. One body names Codex in its scope. The search detects
literal markers, while behavioral and semantic portability require a test.

| Count | Static disposition | Native runtime scope |
| ---: | --- | --- |
| 270 | Universal guidance candidates as text. 150 rules, 40 procedures, 40 templates and 40 workflows. | Rule precedence, invocation, dependencies and workflow execution need explicit mapping if exposed natively. |
| 360 | Potentially compatible skill bodies. Keep selective delivery through the shared library. | Native discovery, activation, packaging and dependency semantics are unverified. Test representative skills before advertising native installation. |
| 90 | Agent guidance requires mapping. Preserve original roles as text; use client-specific agent metadata and permission rules for native registration. | No automatic spawning or import. The existing `AGENT.md` layout is part of AreXoN's artifact format. |
| 119 | General command guidance requires name, invocation and permission adaptation for a native command surface. | Text consumption and native command execution are separate qualification claims. |
| 1 | `command-compare-plan` names Codex in its comparison scope. Keep it as a Codex-scoped procedure unless separately adapted. | No evidence of incompatibility as text or qualification as a Claude operation. |

No hard incompatibility of an inert Markdown body was established. All 840
remain unverified for Claude Code execution. Published Claude skills and custom
subagents have different formats and behavior. Claude's MCP-native skill
support has a documented version floor and ignores some frontmatter and file
features. AreXoN presently serves bound **tool responses**. Do not advertise
MCP-native skill distribution or materialize all 840 items during client startup.
[Skills](https://code.claude.com/docs/en/skills) · [Subagents](https://code.claude.com/docs/en/sub-agents)

## Memory, coordination and telemetry

- Bind both clients to one explicitly registered canonical project root and
  owner-selected storage root. `WorkspaceMemory` binds project/root/instance,
  host filesystem identity, owner and permission scope. Do not equate two
  checkouts by remote URL, basename or branch. Renames, worktrees, Git changes,
  links, foreign roots and stale/missing source bytes need separate tests.
- `search_relevant` and `recall_many` recheck cited bytes and stored generation.
  Start future shared-memory qualification with two read-only consumers under
  the effective intersection of their native permissions. Use a single approved
  writer until cooperative concurrent readers/writers and conflict recovery
  have passed. `save` rechecks generation and uses `OwnedChanges`; a current
  FILE generation publishes last, with no cross-file power-loss guarantee.
  For SQLite task metadata use existing expected revision, generation and fence
  inside the transaction. Preserve the current lock policy; do not silently
  migrate memory to SQLite or attempt direct writes by both clients.
- Keep existing profiles, launchers, selected payloads, native conversations,
  and telemetry history. A future registry version would add per-client
  enrollment, exact config pin and qualification status, treating an existing
  enrollment as Codex. Independently disable either client and leave the other
  selected. Select memory and Dashboard separately, both optional. Runtime and
  library are installed once. Keep update/rollback per installation and delay
  a switch when a client relies on its current files.
- Let each client own permissions, instruction precedence, session lifecycle
  and source edits. Use separate worktrees or coordinate ownership for concurrent
  edits to the same files. No monitor control, global work lock or automatic
  replay. Distinguish shared, fresh facts from native conversation history;
  resume and forks remain native to each client. [Native sessions](https://code.claude.com/docs/en/how-claude-code-works)
- Keep a passive Dashboard with versioned observations keyed by client, project,
  session, parent relationship, source and observation scope. Distinguish tool
  availability from successful MCP use. Preserve raw metric meanings. Claude
  telemetry documents cache-read and cache-write token categories. Track them
  separately from ordinary input/output and separate active time from elapsed
  time. Use native reason/effort, skills, agents, review, memory, errors and
  retry events only when a verified source supports them. Do not add two
  overlapping parent and child scopes or merge cumulative and delta counters.
  Keep UNKNOWN distinct from measured zero. Opt-in OpenTelemetry exporters need
  separate consent. Prefer an existing, bounded local source with no model or
  recurring process. [Monitoring](https://code.claude.com/docs/en/monitoring-usage)

## Options and sequence

Rough planning estimates are engineering days for one contributor, assuming
an already available supported CLI and synthetic fixtures. They exclude owner
approval, signing, public distribution, external review, and waiting for CI.

| Option | Scope, sequencing and reuse | Benefit, risks and effort | Required acceptance and Codex impact |
| --- | --- | --- | --- |
| **A. Existing MCP pilot** | After Codex release preparation, register the current stdio support server in an isolated trusted Claude project with memory off. Exercise handshake, tool listing and one explicitly approved read-only call. Review client-specific guidance text before wider use. No adapter or core rewrite required for the transport experiment. | Tests real boundary early. Existing names/messages mention Codex; startup, trust and server shutdown may differ by Claude version. **1–3 days.** | Test trust denial, negotiation/capability fallback, response fidelity and limits, cancellation/disconnect, and native continuity with endpoint unavailable. Compare Codex activation files byte-for-byte before and after. |
| **B. Full Claude adapter** | After A, separate neutral support assembly from per-client configuration, register an isolated Claude endpoint, then qualify shared read-only memory, client-specific enable/disable, passive metrics and controlled writer conflict handling. Reuse `WorkspaceMemory`, `SQLiteBuild`, `TaskGate`, library, packaging and most reporting. | Supports practical switching. Risk lies in source identity, client permissions, profile migration and incompatible telemetry. **8–15 days** for one OS pilot and adapter, additional effort per platform. | Test back-compat of existing installations and profiles, two-client isolation, stale/missing and foreign sources, concurrent effects and update/rollback. Prove native Codex fallback unchanged and Claude fallback separately. |
| **C. General multi-client SDK** | Derive a stable adapter contract from at least two qualified implementations. Extract capability discovery, config ownership, suspension, native evidence contracts and installer/UI integration. Add interface conformance tests and extension versioning. | Extensible once demand and common behavior are demonstrated. Creates early maintenance and API-compatibility cost. **15–30 days** after evidence from B, excluding a third integration. | Validate schemas and capability downgrade, no automatic translation of approvals, stable existing registrations, opt-out and no cross-client regressions. Highest Codex migration risk. |

Recommend **A, then a targeted B** when the pilot demonstrates a concrete need.
Defer C until repeated adapter requirements justify a platform. None of these
options is part of the current installed Codex release qualification.
