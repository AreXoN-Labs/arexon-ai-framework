# Integration and improvement opportunities

All entries are **research hypotheses**, not accepted architecture, implementation
commitments or final KEEP/IMPROVE/REPLACE/REMOVE/ADD classifications. Sources and
limits are in profiles and capability mappings.

| Candidate direction | Source concepts | Potential AreXoN value | Evidence still needed |
| --- | --- | --- | --- |
| Host-neutral policy/evidence kernel | Codex, Cline, OpenCode, ACP | Shared permission/evidence behavior for CLI and optional UI | Same negative controls and effective instruction/policy evidence across adapters |
| Durable operation ledger | LangGraph savers, MAF storage, OpenAI approval state, Letta versioning | Resume interrupted work without fabricated completion or repeated side effects | Crash/restart/corruption/concurrent-writer and idempotency tests |
| Provenance-preserving knowledge layers | QMD, Aider maps, Mem0, LlamaIndex | Retrieve useful context while retaining original sources and rights | Relevance, poisoning, deletion/export, scope and stale-source tests |
| Qualified optional context transforms | History summaries, LLMLingua | Reduce context/cost only when constraints and task success survive | Controlled held-out tasks, fact/late-instruction retention and measured tokens |
| Portable skills with explicit trust | Agent Skills, public skill catalogs, Superpowers | Reuse ecosystem format while checking provenance, dependencies and permissions | Malicious metadata/archive/scripts, per-bundle rights and observable activation tests |
| Independent evaluation pipeline | SWE-bench grading, Promptfoo assertions, DSPy evaluation | Claims tied to reproducible raw outcomes rather than agent self-report | Licensed fixtures, equal models/budgets, repeat variance and independent review |
| Optional local inference | Ollama and provider adapters | Avoid mandatory paid/proprietary backend for core use | Weight terms, hardware/platform tests, quality/tool behavior and resource bounds |
| Local observability and optional exporters | Langfuse core, OpenAI spans, Phoenix concepts | Inspect evidence, usage and failure state without forced cloud export | Redaction/retention, billing reconciliation, overhead and export portability |
| Explicit protocol boundaries | MCP, ACP, A2A | Tools, clients and remote agents can evolve independently | Version/auth/cancellation conformance and schema/security negative fixtures |

No external project is a wholesale template for the architecture. A small core
and optional adapters may reduce dependency and licensing coupling, but only
Stage 04 may approve that design after Stage 03 comparison and acceptance.
