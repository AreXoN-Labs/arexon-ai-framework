# Architecture patterns and design implications

These are research observations and hypotheses, not approved AreXoN architecture.
Each cited profile includes immutable implementation/schema locators.

| Pattern and source | Observed structure | Potential design implication | Required qualification |
| --- | --- | --- | --- |
| Shared engine with multiple clients — [Cline](projects/cline.md), [OpenCode](projects/opencode.md), [Codex](projects/codex.md) | Core/runtime separated from CLI/UI/protocol | One auditable policy/evidence model for different clients | Same denied action and recovery outcome through GUI, CLI and headless API |
| Replaceable control plane — [OpenHands](projects/openhands.md) | Canvas backend/ACP client separate from SDK conversation/agent | GUI remains optional and backend-neutral | Authentication, backend capability negotiation, UI injection and policy drift tests |
| Explicit state graph — [LangGraph](projects/langgraph.md), [MAF](projects/microsoft-agent-framework.md) | Node/edge/reducer execution plus checkpoint interfaces | Deterministic state transitions and resumable boundaries | Crash/retry/serialization tests with persistent storage and idempotent tools |
| Typed boundaries — [PydanticAI](projects/pydantic-ai.md), [OpenAI Agents](projects/openai-agents.md) | Typed tools/results and explicit run state | Validate data at adapter boundaries | Invalid schemas, incomplete streams, approval replay and budget exhaustion tests |
| Layered knowledge — [QMD](projects/qmd.md), [Mem0](projects/mem0.md), [Letta](projects/letta.md), [LlamaIndex](projects/llamaindex.md) | Retrieval, extracted memory and versioned memory use different stores | Keep original evidence, transcript and derived knowledge separate | Provenance, poisoning, deletion/export, scope isolation and stale-memory tests |
| Context transformations — [Aider](projects/aider.md), [OpenCode](projects/opencode.md), [LLMLingua](projects/llmlingua.md) | Ranked maps, history summaries and learned token selection | Optional transforms with retained-fact and task-success gates | Lost constraints, late instructions, source attribution and measured cost/quality tradeoffs |
| Permission and execution split — [Bubblewrap](projects/bubblewrap.md), [Gemini](projects/gemini-cli.md), [Codex](projects/codex.md) | Decision policy and OS confinement are separate | Fail closed at both boundaries, expose effective policy | Filesystem/network/process negative tests per OS and declared fallback behavior |
| Independent evaluation — [SWE-bench](projects/swe-bench.md), [Promptfoo](projects/promptfoo.md), [DSPy](projects/dspy.md) | Task harness/assertions/optimization outside agent claims | Verify results independently of author self-report | Licensed held-out tasks, equivalent conditions, repeated trials and raw results |
| Replaceable telemetry — [Langfuse](projects/langfuse.md), [Phoenix](projects/phoenix.md), [OpenAI Agents](projects/openai-agents.md) | Span exporters, cost calculations and evaluation UI | Local evidence store and optional standard exporters | Redaction, retention, cost reconciliation and bounded tracing overhead |
| Protocol adapters — [MCP](projects/mcp-spec.md), [ACP](projects/acp.md), [A2A](projects/a2a.md), [Agent Skills](projects/agent-skills-standard.md) | Tools, client sessions, agent tasks and instruction bundles are different contracts | Compose standards behind small adapters | Version negotiation, auth, cancellation, input validation and compatibility fixtures |

Potential modularity follows observable interface boundaries. Scalability,
reliability and maintainability cannot be ranked from repository size or readable
interfaces alone. Large monorepos may share useful contracts but create release,
license and compatibility complexity. Small procedural frameworks may be readable
while relying entirely on the host for actual enforcement. No quantitative quality
score or architectural superiority is assigned.
