# openhands: project assessment

Overall qualification: **PARTIAL**. Tier **A**. Targeted architecture/security/context/recovery cross-section with test-source inspection.

Official documentation entry: [https://docs.openhands.dev/](https://docs.openhands.dev/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands/tree/720355c9b4bab9f5b9ffad5f133d886819f193c8): `720355c9b4bab9f5b9ffad5f133d886819f193c8`, branch `main`, observed `2026-12-13T08:32:34.771664+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T00:05:06Z`. GitHub latest-release metadata: `v1.54.0`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **15** of **3163** enumerated blob paths. README evidence: `E-openhands-002`.
- [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk/tree/fc1719954702f65c97f9eb8d36fc93f5d3b88e57): `fc1719954702f65c97f9eb8d36fc93f5d3b88e57`, branch `main`, observed `2026-12-13T08:37:31.424886+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-13T07:23:42Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `MIT` (non-authoritative; see licensing below). Selected files: **13** of **2385** enumerated blob paths. README evidence: `E-openhands-sdk-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

The current OpenHands/OpenHands snapshot is Agent Canvas, a TypeScript graphical control center with local/remote/cloud backends and ACP agents. The separately pinned software-agent-sdk companion provides Python agent/conversation/event and confirmation-policy implementations. These are two repositories in one project assessment.

Primary language metadata: TypeScript, Python. This is not an exhaustive language census.

## Security and permissions

Canvas self-hosting and backend exposure require network/authentication policy. SDK AlwaysConfirm, NeverConfirm and risk-based policy are application decisions; risk analysis is not a guaranteed security verdict or an OS isolation proof.

## Context, memory and agents

LocalConversation imports a condenser and reconstructs conversations from event state. Canvas profiles route requests to agents/backends; external agent instruction precedence remains host-specific.

EventLog and conversation state provide explicit persistence interfaces. External side effects, corrupt-log recovery and concurrent writer behavior have not been executed.

Canvas can control ACP-compatible coding agents. SDK Agent and conversation objects are the execution layer; Canvas UI behavior does not prove a third-party agent has equivalent permission semantics.

## Installation, updates, requirements and dependencies

Canvas package and self-hosting guides describe local/server/Docker options; companion SDK has a separate Python workspace. No Docker image or server was started.

Node frontend/backend clients, agent servers, Python SDK/provider dependencies and optional cloud services. Root Canvas MIT and SDK MIT were read independently.

## Testing and verification

Selected test source files: **6**; selected CI configurations: **2**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`src/api/automation-service/automation-service.api.test.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/automation-service/automation-service.api.test.ts#L1) — `E-openhands-010`, test source; NOT_RUN.
- [`__tests__/api/cloud/sandbox-service.test.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/__tests__/api/cloud/sandbox-service.test.ts#L1) — `E-openhands-011`, test source; NOT_RUN.
- [`src/api/agent-canvas-updates.test.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/agent-canvas-updates.test.ts#L1) — `E-openhands-012`, test source; NOT_RUN.
- [`tests/cross/test_security_scan_common.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/tests/cross/test_security_scan_common.py#L1) — `E-openhands-sdk-007`, test source; NOT_RUN.
- [`tests/sdk/agent/test_extract_security_risk.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/tests/sdk/agent/test_extract_security_risk.py#L1) — `E-openhands-sdk-008`, test source; NOT_RUN.
- [`tests/sdk/agent/test_security_analysis_event.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/tests/sdk/agent/test_security_analysis_event.py#L1) — `E-openhands-sdk-009`, test source; NOT_RUN.
- [`.github/workflows/ci-script-tests.yml`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/.github/workflows/ci-script-tests.yml#L1) — `E-openhands-015`, CI configuration; NOT_RUN upstream.
- [`.github/workflows/tests-macos.yml`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/.github/workflows/tests-macos.yml#L1) — `E-openhands-sdk-013`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-003 | D | [`README.md:5`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/README.md#L5) | Graphical agent/backend control plane is documented. |
| CAP-020 | I | [`openhands-sdk/openhands/sdk/security/confirmation_policy.py:27`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/security/confirmation_policy.py#L27) | Confirmation policy separates always/never/risk-based application decisions. |
| CAP-025 | I | [`openhands-sdk/openhands/sdk/conversation/event_store.py:45`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/conversation/event_store.py#L45) | Conversation events have an explicit persistent-store abstraction. |
| CAP-040 | I | [`openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py:58`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py#L58) | Local conversation handles interruption events; completed effects remain external. |
| CAP-042 | D | [`docs/ACP_AGENTS.md:1`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/docs/ACP_AGENTS.md#L1) | ACP agent/backend integration is documented. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Both sampled roots MIT; provider tools, images, agents and datasets have independent obligations. No cloud entitlement is granted by those source licenses.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Historical OpenHands Python-controller descriptions do not characterize this current main tree. Full backend/authentication, automation execution and deployment hardening remain PARTIAL.

Consider a replaceable GUI/control plane over explicit backend contracts, append-only conversation events and policy interfaces. Keep UI availability independent of a particular hosted service.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/LICENSE#L1) — `E-openhands-001`; license/notice declaration.
- [`README.md`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/README.md#L1) — `E-openhands-002`; documentation/procedure.
- [`package.json`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/package.json#L1) — `E-openhands-003`; manifest/build configuration.
- [`docs/ACP_AGENTS.md`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/docs/ACP_AGENTS.md#L1) — `E-openhands-004`; documentation/procedure.
- [`docs/SELF_HOSTING.md`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/docs/SELF_HOSTING.md#L1) — `E-openhands-005`; documentation/procedure.
- [`docs/TESTING_MATRIX.md`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/docs/TESTING_MATRIX.md#L1) — `E-openhands-006`; documentation/procedure.
- [`src/api/cloud/sandbox-service.api.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/cloud/sandbox-service.api.ts#L1) — `E-openhands-007`; implementation.
- [`src/api/automation-form-client-tool.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/automation-form-client-tool.ts#L1) — `E-openhands-008`; implementation.
- [`src/api/automation-form-session.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/automation-form-session.ts#L1) — `E-openhands-009`; implementation.
- [`src/api/automation-service/automation-service.api.test.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/automation-service/automation-service.api.test.ts#L1) — `E-openhands-010`; test source; NOT_RUN.
- [`__tests__/api/cloud/sandbox-service.test.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/__tests__/api/cloud/sandbox-service.test.ts#L1) — `E-openhands-011`; test source; NOT_RUN.
- [`src/api/agent-canvas-updates.test.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/agent-canvas-updates.test.ts#L1) — `E-openhands-012`; test source; NOT_RUN.
- [`src/api/agent-canvas-updates.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/agent-canvas-updates.ts#L1) — `E-openhands-013`; implementation.
- [`src/api/agent-profiles-service/agent-profiles-service.api.ts`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/src/api/agent-profiles-service/agent-profiles-service.api.ts#L1) — `E-openhands-014`; implementation.
- [`.github/workflows/ci-script-tests.yml`](https://github.com/OpenHands/OpenHands/blob/720355c9b4bab9f5b9ffad5f133d886819f193c8/.github/workflows/ci-script-tests.yml#L1) — `E-openhands-015`; CI configuration; NOT_RUN upstream.
- [`README.md`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/README.md#L1) — `E-openhands-sdk-001`; documentation/procedure.
- [`LICENSE`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/LICENSE#L1) — `E-openhands-sdk-002`; license/notice declaration.
- [`pyproject.toml`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/pyproject.toml#L1) — `E-openhands-sdk-003`; manifest/build configuration.
- [`openhands-sdk/openhands/sdk/agent/agent.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/agent/agent.py#L1) — `E-openhands-sdk-004`; implementation.
- [`openhands-sdk/openhands/sdk/conversation/__init__.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/conversation/__init__.py#L1) — `E-openhands-sdk-005`; implementation.
- [`openhands-sdk/openhands/sdk/conversation/base.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/conversation/base.py#L1) — `E-openhands-sdk-006`; implementation.
- [`tests/cross/test_security_scan_common.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/tests/cross/test_security_scan_common.py#L1) — `E-openhands-sdk-007`; test source; NOT_RUN.
- [`tests/sdk/agent/test_extract_security_risk.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/tests/sdk/agent/test_extract_security_risk.py#L1) — `E-openhands-sdk-008`; test source; NOT_RUN.
- [`tests/sdk/agent/test_security_analysis_event.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/tests/sdk/agent/test_security_analysis_event.py#L1) — `E-openhands-sdk-009`; test source; NOT_RUN.
- [`openhands-sdk/openhands/sdk/security/confirmation_policy.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/security/confirmation_policy.py#L1) — `E-openhands-sdk-010`; implementation.
- [`openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py#L1) — `E-openhands-sdk-011`; implementation.
- [`openhands-sdk/openhands/sdk/conversation/event_store.py`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/openhands-sdk/openhands/sdk/conversation/event_store.py#L1) — `E-openhands-sdk-012`; implementation.
- [`.github/workflows/tests-macos.yml`](https://github.com/OpenHands/software-agent-sdk/blob/fc1719954702f65c97f9eb8d36fc93f5d3b88e57/.github/workflows/tests-macos.yml#L1) — `E-openhands-sdk-013`; CI configuration; NOT_RUN upstream.
