# Technology selection and tradeoffs

All choices are **PROPOSED / PARTIAL**, with exact artifacts, dependencies and
platform performance NOT_RUN. Research tools written in Python did not preselect
the product language. ADRs 002–005/016/018 record alternatives and reconsideration
triggers. [Evidence register](evidence-register.csv) pins accepted sources by SHA
and new official-document observations by version/section and access date.

## Comparable implementation candidates

Assess the same workload: offline metadata/source reading, policy/evidence records,
SQLite-backed projects, incremental context preparation, a small CLI and optional
process/protocol adapters. There is no measured numeric score or popularity ranking.

| Candidate | Workload fit and testability | Resource/security implications | Distribution/maintenance cost | Proposed outcome |
| --- | --- | --- | --- | --- |
| Python | Stdlib JSON/TOML/SQLite, straightforward deterministic tests and data transformations; broad optional AI interoperability | Interpreter/startup/memory cost must be measured; dynamic types need runtime validation; no untrusted import | One authored language; developer wheel simple, beginner bundle includes interpreter/native-library and per-OS qualification work | Core/CLI proposal, CPython 3.14 family; exact patch/artifact pinned later |
| Go | Typed CLI/process/network contracts, native builds and concurrency suit a compact local tool | Garbage-collected runtime still has allocation/latency costs; types do not provide OS confinement | Strong native-delivery alternative; SQLite requires a separately reviewed driver/CGO or alternate implementation; AI packages can use protocols | Retain serious fallback if Python packaging or resource gates fail |
| Rust | Ownership/type checks and explicit control suit native brokers or proven hot paths | Memory safety helps but unsafe/FFI and OS policy still need audit; not automatic sandboxing | Native targets have distinct support tiers; compilation/FFI/dependency expertise increases initial maintenance | No core Rust or helper now; revisit only with measured bottleneck or a qualified native security boundary |
| TypeScript | Typed interfaces and client/UI ecosystem suit a future dashboard or SDK adapter | Types erase and do not validate runtime payloads; Node/runtime and dependency supply chain remain | Adds runtime/build chain to an offline data CLI; useful only when an actual UI/client needs it | Future UI/adapter candidate, not required for initial core |
| JavaScript | Interoperates with JS clients without TypeScript compilation | No static type guard; same runtime/input/security obligations | Saves a compiler but increases manual contract discipline; no advantage established for this core workload | Not a second implementation language; optional external ecosystems remain interoperable |

These are qualitative engineering judgments tied to the workload. Benchmark
startup, RSS/peak memory, large-source throughput, SQLite contention, packaging
size, cold/warm CLI latency and developer/test burden before confirming the choice.
Use identical fixtures and report failures, OS/backend and artifact identities.
No claim that one language is universally faster, safer or cheaper is made.

## Data/configuration candidates

| Technology | Decision and reason | Limits and admission |
| --- | --- | --- |
| SQLite | Embedded project state with transactional constraints; no mandatory server/admin service | Optional CPython module/native library availability, locks, sync and exact version must be checked; local qualified filesystem only |
| JSON / JSONL | Strict versioned machine envelopes and bounded event streams, language-neutral data | Reject duplicate keys/nonfinite values, oversized/deep/partial frames; schema validity is not truth |
| TOML 1.0 | Human-authored project configuration read through stdlib tomllib | tomllib does not write TOML; do not rewrite user formatting. Generated receipts/config overlays use separate JSON records and an explicit merge/inspection policy |
| YAML 1.2.2 | No canonical executable runtime configuration in MVP | Host-required CI/frontmatter may have a restricted, separately qualified parser/adapter; tags/anchors/merges are not executed or trusted. Avoid a new mandatory parser solely for YAML familiarity |

Proposal: explicit versioned dataclasses/validators for the small initial contracts,
with published JSON schema documents after Stage 05. Do not claim a handwritten
subset implements full JSON Schema. If full generic schema handling is needed,
compare and admit one maintained validator and its transitive rights/tests instead
of building an accidental standards engine. No dependency is installed here.

## Configuration precedence and mutation boundary

Framework operational defaults resolve from explicit invocation options, then a
trusted project TOML, then an explicitly admitted user defaults file, then built-ins.
Host/owner security constraints bound every layer; effective grants are an
intersection of allowed scopes, never created by a config value. Trust approves
exact config content for its declared role and does not expand host authority.
Unknown security-relevant precedence/scope blocks the affected action. Native AI
client precedence remains adapter-specific and independently observed.

MVP generates JSON receipts and derived plans, not active configuration overlays.
Project initialization may offer a new original static TOML template only when the
path is absent and owned apply is requested; it never rewrites an existing TOML
file or preserves comments by pretending tomllib is a writer. Future overlays need
an explicit precedence/migration contract and renewed trust before activation.

## Runtime/build boundary and qualification

CPython 3.14 is a proposed maintained family, not a reproducible binary pin. The
observed 3.14 documentation identifies 3.14.11; implementation must select a reviewed
patch, build, SQLite library/options, OS/architecture and exact hashes. Python's
SQLite module is optional; missing support produces a diagnostic, not hidden system
installation. One authored language does not mean no third-party native runtime.
CPython/SQLite and packaging tools have their own rights/notices.

First developer delivery: verified pure-Python wheel in an isolated user environment, with a separately qualified isolated/no-site startup/import-root entrypoint. A venv or ordinary console script alone does not provide that boundary.
Beginner delivery: separately qualified per-OS bundled CPython artifact; PyInstaller
is a build-time candidate, not an installed or fully rights-cleared dependency.
Its GPL exception and Apache-file scopes must be checked against exact files and
all bundled dependencies. The emitted application cannot be declared universally
MIT merely from the bundler's exception. Go remains an alternative if this delivery
path is too costly or fails resource/platform qualification.

Stage 05 must pin accepted versions/build inputs, schema details and qualification
budgets. Stage 06 must execute clean-install/use/uninstall and resource tests.
No performance benefit, supported OS, binary supply chain or security property is
qualified by this comparison alone.
