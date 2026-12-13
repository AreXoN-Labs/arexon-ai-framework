# Security and privacy analysis

Overall: **PARTIAL**. This is static threat-boundary research, not a penetration
test, vulnerability certification or claim that any project is unsafe in every
configuration. No attacks or untrusted components were executed.

| Finding | Source evidence | Implication for future AreXoN | Status |
| --- | --- | --- | --- |
| Approval does not confine execution | [ACP](projects/acp.md) v2 security trust model; [Bubblewrap](projects/bubblewrap.md) README and C source; [Codex](projects/codex.md) policy/sandbox split | Treat policy and OS enforcement as separate qualified boundaries | PARTIAL: source-backed; native negative tests NOT_RUN |
| In-process runtime is not crash isolation/sandbox | [Copilot](projects/copilot.md) in-process-runtime document | Expose process/isolation mode and never imply it from an SDK API | PASS for documentary warning; runtime behavior NOT_RUN |
| File backend can expose host filesystem | [Deep Agents](projects/deepagents.md) memory middleware warning | Sandboxing or explicit file approval must exist outside memory prompt conventions | PARTIAL |
| Volatile checkpoints are not durable recovery | [LangGraph](projects/langgraph.md) InMemorySaver warning, separate backend contract; [MAF](projects/microsoft-agent-framework.md) FileCheckpointStorage | Declare storage type and test crash/restart rather than inferring durability from a class name | PARTIAL |
| Context/memory can retain or amplify malicious content | [QMD](projects/qmd.md) config trust; [Mem0](projects/mem0.md) identity/search validation; [Letta](projects/letta.md) scoped memory roots | Keep original evidence, provenance, scope, deletion and trust decisions | PARTIAL; poisoning/cross-user tests NOT_RUN |
| Tool discovery and publisher proof are insufficient | [MCP Registry](projects/mcp-registry.md) DNS/auth/moderation; [MCP SDK](projects/mcp-python-sdk.md) client/auth | Require package integrity and local permission review before execution | PARTIAL |
| Cancellation does not undo external effects | [MAF](projects/microsoft-agent-framework.md) middleware failure/thread warning; [Cline](projects/cline.md) worktree transaction | Persist operation IDs/results and establish idempotency before retries | PARTIAL |
| Tracing and export can disclose sensitive payloads | [OpenAI Agents](projects/openai-agents.md) exporters/docs, [Promptfoo](projects/promptfoo.md) interrupted-export test source, [Langfuse](projects/langfuse.md) cost/trace UI | Opt-in export, redaction/retention, test secret and personal-data handling | PARTIAL; redaction test not executed here |
| Abandoned/restricted source changes supply-chain options | [Roo](projects/roo-code.md), [AutoGen](projects/autogen.md), [Continue](projects/continue.md), [Daytona](projects/daytona.md), [OpenAI Skills](projects/openai-skills.md) | Check maintenance/support and exact distribution before adopting | PASS for observed source/API states; future support unknown |

External requirements were read only. No global installation, host hook,
observer, private configuration, credentials or runtime policy was changed.
Public artifacts contain original research and public source locators only.
Publication checks must cover all outgoing file sizes and newly reachable history;
finite regex/manual review is PARTIAL for exhaustive detection even when its
specific check passes. Dependency/CVE resolution and all transitive supply-chain
analysis are NOT_RUN; discovered license/maintenance limitations are preserved.
