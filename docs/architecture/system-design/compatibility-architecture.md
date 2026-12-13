# Compatibility architecture

One policy/source/state/evidence model serves separately negotiated clients and
providers. [69 accepted potential cells](compatibility-allocation.csv) across
23 environments and macOS/Windows/Linux remain **NOT_RUN**. SDK, host, protocol,
endpoint and inference runtime roles are not interchangeable. Source availability
never becomes native compatibility (ADR 012).

## Capability descriptor and coverage

Each adapter reports exact client/artifact/version, OS/architecture, protocol,
model/provider where applicable, available tools/events, effective configuration
observability, file/process/network authority, approval controls, instruction
limits, delivery telemetry, usage semantics, session/recovery and cancellation.
Each field is supported/unsupported/unknown **in a declared observed scope**;
unknown does not default to full support. Version mismatch returns UNSUPPORTED
or a reduced explicitly negotiated contract. No automatic permissive fallback.

Native host policy can be stricter than AreXoN. Neither an adapter nor a context
manifest may relax it. When a host acts outside the framework broker, authorization,
isolation and completion enforcement stay host-scoped/unknown; AreXoN's local gate
cannot control the whole client. Artifacts/config files and an API connection are
not evidence of instruction use or safe native execution.

## First adapter: OpenAI Codex

| Delivery level | Proposed scope | Required evidence |
| --- | --- | --- |
| MVP handoff | Prepare an inert versioned task/context manifest and explicit file handoff; accept sanitized user-supplied result references | Fixture transport identity, exact-byte source scope and denied actions; no automatic native session/config mutation |
| Later supervised CLI | Qualified `codex exec --json` wrapper through C05 execution admission, pinned client/settings and bounded JSONL parser | Native install/use/permission/cancellation/delivery/usage tests in verified isolation, no private global config or credentials |
| Optional richer control | Separately qualified app-server stdio integration where interactive approvals/events justify complexity | Exact protocol/schema/artifact, host policy observability, backpressure, authentication and negative approval tests |

Official documentation observed on 2026-12-13 describes CLI JSONL events/usage,
layered config and native instruction limits; it does not qualify this adapter.
The current docs also redirect older developer URLs to ChatGPT Learn. Preserve
that dated documentary observation separately from the Stage 02 Codex source SHA
`405de5bd73a459e005c330a20a3fee576d0ad1bc`. Do not imply they are one tested release.
The app-server transport is a different contract from MCP; no Node SDK is needed
just to exchange bounded JSONL through a qualified subprocess. Non-loopback listeners
and experimental transports are outside the initial design path.

The handoff can establish prepared/emitted bytes, not complete model delivery,
effective session settings, semantic compliance or host-wide enforcement. Missing
native attestation blocks the corresponding completeness claim. Adapter tests may
qualify synthetic transport contracts separately from real native behavior.

## Whole-launch admission for native ambient executables

Official non-interactive documentation warns that project-defined MCP servers can
run commands outside the native sandbox ([dated source](https://learn.chatgpt.com/docs/non-interactive-mode),
E04-028). Pinning the Codex binary and sandbox flags therefore cannot qualify an
entire launch. Before any future supervised invocation/resume, C08 must inventory
all effective native startup/config layers and ambient executable paths: MCP
servers, lifecycle hooks, shell startup, plugin loaders and executable skill
resources. C02/C05 intake binds exact config/bundle/executable identities, grants,
rights and drift checks to the approved action; unknown or unadmitted startup paths
block the launch. Discovery itself never executes them to learn what they do.

Use a clean explicitly declared environment/config/state scope without importing
saved host trust or credentials. Never automatically pass `--trust`, import native
trust, modify global client configuration, disable managed controls or inherit a
broad shell environment. Native sources that cannot be observed or safely scoped
remain a BLOCKED supervised-launch prerequisite, even if handoff fixtures pass.

A qualified outer OS boundary must enclose the native client and its complete
local child-process tree, including ambient MCP/hook processes; remote endpoints
need separately granted egress/auth and remain outside local process containment.
Future negative tests launch a synthetic ambient MCP/hook that tries filesystem
and network actions outside the native sandbox and verify the outer boundary denies
them. Include config/executable mutation before launch, unknown startup paths and
an attempted saved-trust import. No native launch or attack is run in Stage04;
MVP handoff stays inert and does not change host configuration.

## Other integration paths

Claude Code, Gemini CLI and OpenCode need independent discovery/tool/approval/event
mappings. Copilot and Cursor require exact engine/artifact rights and capability
review; no proprietary subscription is required by core. Local model endpoints are
optional model providers, not full instruction/tool hosts; weights, hardware,
telemetry and offline behavior require their own admission. Cline/OpenHands and
other accepted targets remain optional; historical/closed/absent engines keep their
limits. MCP (tools/resources), ACP (client-agent), A2A (agent tasks) and bundle
formats use distinct adapters, not one falsely equivalent protocol.

UCF-018 supplies a protocol-neutral authentication boundary. MCP credentials do
not become a dependency of A2A, notifications or remote compute. Each optional
adapter has its own identity, scope, egress, cancellation, rights and cost tests.
Cross-platform core logic is not evidence that every external tool supports every
OS. Unsupported cells remain visible; no complete ECC/client parity is claimed.
