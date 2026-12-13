# Codex adapter specification

C08 is the first proposed client adapter. **Native qualification NOT_RUN**; this
stage specifies independent install/test boundaries, without touching global ECC,
private reports, host trust, existing AGENTS/config/hooks/skills or credentials.

## MVP: inert independent integration

The adapter inspects only explicitly admitted client artifact/version/config metadata;
metadata discovery does not execute `codex --version`, MCP, hooks or tools. Unknown
native config/effective settings/delivery/telemetry stay unknown. A read-only adapter
capability descriptor cannot grant permissions or prove native instructions loaded.

`task handoff` exports a fresh Source/Instruction/ContextPlan manifest and original
pages to a new owned project-scoped `.arexon/integration/codex/<digest>/` bundle,
with an InstallReceipt for exactly owned files. Use original fixture instructions,
role/skill selections and unsupported-operation lists. Do not overwrite or append to
existing project/global AGENTS.md or .codex config. The user may inspect/use the
inert artifact explicitly; successful export proves only prepared/emitted bytes.

Sessions are mapped to AreXoN Session IDs with declared native identity observation;
handoff does not access/import host transcripts. Checkpoint/resume operates on local
inspectable metadata only; no native session/effect replay claim. Verification uses
actual artifact/source/evidence checks, with distinct reviewer assurance and unknown
native scope disclosed. Token telemetry is UNAVAILABLE/null in handoff, never a
fake zero or byte-derived native count. Uninstall removes only unchanged owned
integration files; modified/unrelated files remain and are reported. No global repair.

## Later supervised native qualification

Before launch/resume, admit exact client executable/artifact, source/config/skills/
agents/tool/plugin/MCP/hook startup identities, runtime/loader and effective policy.
No auto --trust, saved-trust import, broad environment inheritance or disabling
managed controls. Create a dedicated test configuration/state namespace from original
public/synthetic data, isolated from existing global installations. Unknown ambient
executables/config block launch; outer qualified confinement covers the entire local
process tree, not only native shell-tool calls. Remote egress/auth remain separate.

A pinned supported CLI JSONL or app-server stdio mapping must declare available tool
contracts, session/cancellation behavior, instruction hierarchy/byte limits, native
usage/cumulative/subset semantics and unsupported fields. Do not assume identical
capabilities across versions/clients/OS. Schema/protocol conformance is not OS isolation.
Tests must include ambient MCP/hook escape, config/binary drift, denied scope,
truncated instruction output, unknown effective overrides, repeated events, cancellation,
session restart and retained external effects. No native run occurs in Stage 05.

The accepted source observation ([openai/codex](https://github.com/openai/codex/tree/405de5bd73a459e005c330a20a3fee576d0ad1bc) at `405de5bd73a459e005c330a20a3fee576d0ad1bc`) and dated official documentation
remain distinct from the actual artifact later selected. See the accepted [compatibility
architecture](../../architecture/system-design/compatibility-architecture.md) and
[non-interactive documentation](https://learn.chatgpt.com/docs/non-interactive-mode).
Future native/source/artifact/model rights and costs cannot become a mandatory free-core
dependency or block authoring the offline core. Every claimed support cell needs actual
independent version/OS/backend evidence; all current cells remain NOT_RUN.
