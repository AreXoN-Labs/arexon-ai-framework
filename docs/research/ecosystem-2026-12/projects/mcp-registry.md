# mcp-registry: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://registry.modelcontextprotocol.io/](https://registry.modelcontextprotocol.io/). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [modelcontextprotocol/registry](https://github.com/modelcontextprotocol/registry/tree/5d21edfb3968d76a4858e6d8d97b9a732a491232): `5d21edfb3968d76a4858e6d8d97b9a732a491232`, branch `main`, observed `2026-12-13T08:32:42.759001+00:00`. Archived flag: `False`; last pushed metadata: `2026-12-11T15:50:07Z`. GitHub latest-release metadata: `v1.8.26`. It does not version this HEAD snapshot. API license classification: `NOASSERTION` (non-authoritative; see licensing below). Selected files: **13** of **707** enumerated blob paths. README evidence: `E-mcp-registry-002`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Go service stores and publishes MCP server metadata, with namespace identity proof and version selection.

Primary language metadata: Go. This is not an exhaustive language census.

## Security and permissions

DNS/signature/GitHub authentication validates publishing identity; moderation policy does not certify package behavior or authorize tool execution.

## Context, memory and agents

Metadata discovery helps hosts find tools; it is not automatic installation or prompt trust.

Registry records are catalog state, not user conversation memory.

No agent scheduler; a discovery infrastructure component.

## Installation, updates, requirements and dependencies

Go service/CLI with deployment configuration and CI; deployment was not run.

Go dependencies, registry database, DNS/GitHub verification and external package registries.

## Testing and verification

Selected test source files: **4**; selected CI configurations: **1**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.

- [`internal/api/handlers/v0/auth/common_test.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/api/handlers/v0/auth/common_test.go#L1) — `E-mcp-registry-005`, test source; NOT_RUN.
- [`internal/service/registry_service_publish_transaction_test.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/service/registry_service_publish_transaction_test.go#L1) — `E-mcp-registry-010`, test source; NOT_RUN.
- [`internal/service/registry_service_test.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/service/registry_service_test.go#L1) — `E-mcp-registry-011`, test source; NOT_RUN.
- [`tests/integration/main.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/tests/integration/main.go#L1) — `E-mcp-registry-012`, test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/.github/workflows/ci.yml#L1) — `E-mcp-registry-013`, CI configuration; NOT_RUN upstream.

## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-017 | I | [`internal/service/registry_service.go:123`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/service/registry_service.go#L123) | Metadata registry service implementation. |
| CAP-018 | I | [`internal/api/handlers/v0/auth/dns.go:38`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/api/handlers/v0/auth/dns.go#L38) | Publisher identity proof; distinct from runtime tool authorization. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root LICENSE declares an MIT-to-Apache-2.0 transition: new code/specification contributions and consented relicensing use Apache-2.0; non-specification documentation uses CC-BY-4.0; earlier contributions without relicensing consent retain MIT. Contribution-level attribution/consent is unresolved; no blanket MIT or Apache reuse clearance.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

Publication transaction tests are source evidence; malicious-package, namespace takeover and production availability tests are NOT_RUN.

Consider separating discovery metadata, publisher identity, package integrity and local approval gates.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`LICENSE`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/LICENSE#L1) — `E-mcp-registry-001`; license/notice declaration.
- [`README.md`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/README.md#L1) — `E-mcp-registry-002`; documentation/procedure.
- [`go.mod`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/go.mod#L1) — `E-mcp-registry-003`; manifest/build configuration.
- [`internal/api/handlers/v0/auth/common.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/api/handlers/v0/auth/common.go#L1) — `E-mcp-registry-004`; implementation.
- [`internal/api/handlers/v0/auth/common_test.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/api/handlers/v0/auth/common_test.go#L1) — `E-mcp-registry-005`; test source; NOT_RUN.
- [`internal/api/handlers/v0/auth/dns.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/api/handlers/v0/auth/dns.go#L1) — `E-mcp-registry-006`; implementation.
- [`docs/modelcontextprotocol-io/authentication.mdx`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/docs/modelcontextprotocol-io/authentication.mdx#L1) — `E-mcp-registry-007`; documentation/procedure.
- [`docs/modelcontextprotocol-io/moderation-policy.mdx`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/docs/modelcontextprotocol-io/moderation-policy.mdx#L1) — `E-mcp-registry-008`; documentation/procedure.
- [`internal/service/registry_service.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/service/registry_service.go#L1) — `E-mcp-registry-009`; implementation.
- [`internal/service/registry_service_publish_transaction_test.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/service/registry_service_publish_transaction_test.go#L1) — `E-mcp-registry-010`; test source; NOT_RUN.
- [`internal/service/registry_service_test.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/internal/service/registry_service_test.go#L1) — `E-mcp-registry-011`; test source; NOT_RUN.
- [`tests/integration/main.go`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/tests/integration/main.go#L1) — `E-mcp-registry-012`; test source; NOT_RUN.
- [`.github/workflows/ci.yml`](https://github.com/modelcontextprotocol/registry/blob/5d21edfb3968d76a4858e6d8d97b9a732a491232/.github/workflows/ci.yml#L1) — `E-mcp-registry-013`; CI configuration; NOT_RUN upstream.
