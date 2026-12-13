# Unified capability catalog

Every entry is a proposed behavior contract, not a module or implemented feature. Full fields, evidence roles, source deltas, permissions, risks, rights and acceptance criteria are in [capability-catalog.json](capability-catalog.json). [CSV index](capability-catalog.csv).

| ID | Behavior | Category | Decision | Cohort |
| --- | --- | --- | --- | --- |
| UCF-001 | Portable task command interface | Interaction | IMPROVE | MVP |
| UCF-002 | IDE workspace integration | Interaction | INTEGRATE | Beta |
| UCF-003 | Optional graphical agent control | Interaction | DEFER | Beta |
| UCF-004 | Provider-neutral model routing | Models | IMPROVE | Alpha |
| UCF-005 | Local inference endpoint integration | Models | INTEGRATE | Alpha |
| UCF-006 | Typed tool contracts | Contracts | KEEP | Foundation |
| UCF-007 | Reversible artifact change sets | Artifacts | IMPROVE | Alpha |
| UCF-008 | Structural source context maps | Knowledge | DEFER | Beta |
| UCF-009 | Project knowledge retrieval | Knowledge | IMPROVE | Alpha |
| UCF-010 | Instruction discovery | Instructions | IMPROVE | Foundation |
| UCF-011 | Portable skill bundle manifests | Packages | KEEP | Foundation |
| UCF-012 | Skill metadata validation | Packages | IMPROVE | MVP |
| UCF-013 | On-demand bundle installation | Packages | IMPROVE | Alpha |
| UCF-014 | Reusable task workflow recipes | Workflows | KEEP | MVP |
| UCF-015 | MCP client connectivity | Interoperability | INTEGRATE | Beta |
| UCF-016 | MCP server exports | Interoperability | INTEGRATE | Beta |
| UCF-017 | Tool registry discovery and publisher identity | Interoperability | IMPROVE | Beta |
| UCF-018 | Scoped credential lifecycle and authentication integration | Security | INTEGRATE | Beta |
| UCF-019 | Permission policy evaluation | Security | IMPROVE | Foundation |
| UCF-020 | Sensitive-action human approval | Security | IMPROVE | Alpha |
| UCF-021 | OS execution confinement | Security | INTEGRATE | Alpha |
| UCF-022 | Stateful graph workflow execution | Workflows | IMPROVE | Beta |
| UCF-023 | Agent delegation with task ownership | Agents | IMPROVE | Beta |
| UCF-024 | Checkpoint representations and scope | Recovery | IMPROVE | Alpha |
| UCF-025 | Conversation history persistence | Memory | IMPROVE | Alpha |
| UCF-026 | Semantic memory operations | Memory | IMPROVE | Beta |
| UCF-027 | Versioned memory synchronization | Memory | DEFER | Future Extensions |
| UCF-028 | Conversation compaction | Context | IMPROVE | Beta |
| UCF-029 | Learned prompt compression | Context | RESEARCH | Future Extensions |
| UCF-030 | Context, request and spend budgets | Context | IMPROVE | Alpha |
| UCF-031 | Usage cost attribution | Observability | IMPROVE | Alpha |
| UCF-032 | Execution tracing and exporters | Observability | INTEGRATE | Beta |
| UCF-033 | Automated case evaluation | Verification | IMPROVE | Alpha |
| UCF-034 | Software patch benchmark adapter | Benchmarks | INTEGRATE | Release Candidate |
| UCF-035 | Prompt/program optimization | Evaluation | RESEARCH | Future Extensions |
| UCF-036 | Offline model and tool test doubles | Verification | KEEP | Alpha |
| UCF-037 | Extension and lifecycle hook contracts | Extensions | IMPROVE | Alpha |
| UCF-038 | Cross-platform distribution | Distribution | IMPROVE | Alpha |
| UCF-039 | Structured model outputs | Contracts | KEEP | Alpha |
| UCF-040 | Execution cancellation | Reliability | IMPROVE | Alpha |
| UCF-041 | Agent-to-agent interoperability | Interoperability | DEFER | Future Extensions |
| UCF-042 | Client-to-agent interoperability | Interoperability | INTEGRATE | Beta |
| UCF-043 | Evidence-bound completion gates | Verification | IMPROVE | MVP |
| UCF-044 | Digest-scoped configuration trust | Security | IMPROVE | MVP |
| UCF-045 | Sanitized evaluation and report export | Privacy | IMPROVE | Beta |
| UCF-046 | Application resource access control | Security | IMPROVE | Beta |
| UCF-047 | External durable workflow integration | Workflows | DEFER | Future Extensions |
| UCF-048 | Delegated context filtering | Context | IMPROVE | Alpha |
| UCF-049 | Grounding and source-quality evaluation | Verification | IMPROVE | Beta |
| UCF-050 | Specialist package quality evaluation | Packages | IMPROVE | Beta |
| UCF-051 | Instruction hierarchy resolution | Instructions | ADD | Foundation |
| UCF-052 | Smart Reader complete-delivery qualification | Instructions | ADD | MVP |
| UCF-053 | Immutable source and document snapshots | Provenance | KEEP | Foundation |
| UCF-054 | Knowledge and context provenance | Provenance | IMPROVE | Alpha |
| UCF-055 | Stale context and evidence invalidation | Context | ADD | Alpha |
| UCF-056 | Measured versus estimated token telemetry | Observability | REPLACE | Alpha |
| UCF-057 | Atomic durable checkpoint publication | Recovery | IMPROVE | Alpha |
| UCF-058 | Safe resume and side-effect reconciliation | Recovery | IMPROVE | Alpha |
| UCF-059 | Operation evidence journal | Evidence | IMPROVE | Foundation |
| UCF-060 | Independent verification and review workflow | Verification | IMPROVE | MVP |
| UCF-061 | Critical hook failure contracts | Reliability | REPLACE | Alpha |
| UCF-062 | Supervised scheduling and background work | Workflows | DEFER | Beta |
| UCF-063 | Read-only project and environment diagnostics | Diagnostics | IMPROVE | Alpha |
| UCF-064 | Guided repair with guarded rollback | Diagnostics | IMPROVE | Beta |
| UCF-065 | Ownership-aware install, uninstall and migration | Distribution | IMPROVE | Alpha |
| UCF-066 | Verified update planning and rollback | Distribution | REPLACE | Beta |
| UCF-067 | Dependency, license and rights intake | Licensing | IMPROVE | Foundation |
| UCF-068 | Privacy and publication checks | Privacy | IMPROVE | MVP |
| UCF-069 | Project-scoped workspace and state management | Projects | IMPROVE | Foundation |
| UCF-070 | Task planning, work items and decision records | Projects | IMPROVE | Alpha |
| UCF-071 | Bounded loops, concurrency and backpressure | Reliability | IMPROVE | Alpha |
| UCF-072 | Terminal multiplexer integration | Interaction | DEFER | Future Extensions |
| UCF-073 | Git worktree collaboration integration | Artifacts | DEFER | Beta |
| UCF-074 | Notification and message connectors | Interaction | DEFER | Future Extensions |
| UCF-075 | Opt-in observation and learned procedure capture | Learning | RESEARCH | Future Extensions |
| UCF-076 | Retention, deletion and derived-data invalidation | Privacy | IMPROVE | Alpha |
| UCF-077 | Knowledge graph relationships | Knowledge | DEFER | Future Extensions |
| UCF-078 | Remote compute and specialized control-plane brokerage | Integrations | RESEARCH | Future Extensions |
| UCF-079 | Browser and desktop interaction adapters | Integrations | DEFER | Future Extensions |
| UCF-080 | Multilingual user documentation and discovery metadata | Documentation | DEFER | Stable 1.0 |
| UCF-081 | Cross-client capability negotiation and conformance | Compatibility | IMPROVE | Alpha |
| UCF-082 | Instruction deduplication and conflict analysis | Packages | ADD | Alpha |
| UCF-083 | Dependency-compatible package selection | Packages | IMPROVE | Alpha |
| UCF-084 | Non-destructive state import and migration | Recovery | IMPROVE | Beta |
| UCF-085 | Execution truth and evidence verification | Evidence | ADD | Beta |
| UCF-086 | Controlled benchmark experiment orchestration | Benchmarks | IMPROVE | Release Candidate |
| UCF-087 | Upstream-exclusive commercial branding distribution | Scope exclusion | REMOVE | Future Extensions |
| UCF-088 | Curated host and task profiles | Packages | IMPROVE | Beta |

## Interpretation

87 candidates remain in potential scope and one upstream-branding behavior is excluded. Empty implementation lists mean no suitable complete target implementation established, not proof of upstream absence. D/I/S/T and partial-overlap roles remain separate from target execution NOT_RUN. Full target criteria strengthen or generalize source concepts; KEEP does not approve code reuse.

Source helpers, specialist topics, aliases and copies are retained through the trace/edge registers rather than counted as separate core capabilities. The taxonomy is research input and can be split/merged with trace preservation during later accepted design.
