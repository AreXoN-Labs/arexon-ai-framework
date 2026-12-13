# Ecosystem overview and coverage

The main divide is between hosts that operate on a developer workspace, libraries
that build agents, knowledge/evaluation services and interoperability contracts.
The [project inventory](project-inventory.csv) records a reason and scope for each
entry; profiles link exact sources. No popularity/stars metric substitutes for
technical relevance or maintenance.

| Layer / owner research area | Principal sampled evidence | Boundary |
| --- | --- | --- |
| Coding assistants and developer productivity | OpenCode, Aider, Cline, Codex; Gemini, Roo, Continue | Host controls workspace/tools; speed/productivity not measured |
| Agent orchestration and multi-agent systems | LangGraph, Microsoft Agent Framework, PydanticAI, OpenAI Agents; CrewAI, AutoGen, Semantic Kernel | SDK/graph runtime is different from a ready-made coding host |
| Agent skills and extension ecosystems | Agent Skills standard, Anthropic Skills, historical OpenAI Skills, Superpowers | Instructions and scripts depend on host activation and permission policy |
| Context engineering/compression/token optimization | Aider RepoMap/ChatSummary, OpenCode/Cline compaction, LLMLingua, QMD | Retrieval, summaries and learned compression have different loss modes |
| Persistent memory and project knowledge | Letta Code, Mem0, LlamaIndex, QMD | Memory extraction, transcript storage and document index are distinct |
| Instruction discovery | Native Codex and Cline rule loading; skill standard | Source discovery is not proof of full delivery or instruction compliance |
| Workflow automation | OpenHands Canvas, CrewAI Flows, LangGraph, MAF | Schedulers/integrations not all executed or audited |
| Evidence-based execution and automated verification | Superpowers procedure, Promptfoo, DSPy, SWE-bench | Documented evidence procedure is not a mandatory machine gate |
| Session recovery and checkpoint management | Cline, LangGraph, MAF, Codex, OpenAI Agents, Gemini | File/history/graph checkpoints do not roll back external side effects |
| Security/sandboxing and permission management | Bubblewrap, native hosts, OpenHands confirmation policy, ACP guidance | Approval and schema checks do not replace OS isolation |
| MCP integrations and tool discovery | MCP spec/Python SDK/Registry, QMD, host clients | Registry identity is not malicious-tool certification |
| Automated testing and AI benchmarks | Promptfoo, DSPy, SWE-bench; selected source tests across hosts | No benchmark scores or all-project test pass claims reproduced |
| Observability and cost monitoring | Langfuse, Phoenix, OpenAI tracing, Pydantic usage | Trace/cost observation is not hard budget enforcement or privacy assurance |
| Graphical management interfaces | OpenHands Canvas, Cline/OpenCode documented desktop UI, Langfuse | UI features do not imply shared policy or platform parity |
| Cross-platform installation and updates | Host READMEs/manifests and selected CI/configuration | All actual installer/update/platform execution NOT_RUN |
| Local AI integration | Ollama server, Continue adapter, QMD local models | Open-source code does not license weights or eliminate hardware cost |
| Client-agent and agent-agent interoperability | ACP and A2A normative schemas | Separate contracts from MCP tool/resource exchange |

Important current-source changes are documented in individual profiles: Roo and
AutoGen are archived; Continue README says maintenance ceased even though API
archived=false; Semantic Kernel points to MAF; Letta points to Letta Code;
OpenHands main is now Agent Canvas; Daytona says development moved private;
OpenAI Skills is deprecated and points to Plugins. These are pinned source/API
observations. They do not prove the absence of independent maintained forks.

Closed services and restricted/source-available components are retained to study
interfaces and constraints. They are not recommended as mandatory dependencies
for a free standalone open-source project. The sampled set is broad but the public
ecosystem is open-ended; see [limitations](limitations.md).
