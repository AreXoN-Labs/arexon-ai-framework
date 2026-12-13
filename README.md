<div align="center">

<img src="./banner.png" alt="AreXoN AI Framework" width="100%">

# AreXoN AI Framework

### An extensible framework for reliable AI-assisted work

![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Early%20Development-orange?style=for-the-badge)
![Open Source](https://img.shields.io/badge/Open%20Source-Yes-00BFFF?style=for-the-badge)
![Platform](https://img.shields.io/badge/Target-macOS%20%7C%20Windows%20%7C%20Linux-0078D4?style=for-the-badge)

**Build · Automate · Verify · Improve**

</div>

---

## Table of Contents

- [Overview](#overview)
- [Project Vision](#project-vision)
- [Development Status](#development-status)
- [Planned Capabilities](#planned-capabilities)
- [Architecture](#architecture)
- [AI Integrations](#ai-integrations)
- [Installation](#installation)
- [Usage](#usage)
- [Security](#security)
- [Testing and Benchmarks](#testing-and-benchmarks)
- [Documentation](#documentation)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

AreXoN AI Framework is an independent open-source initiative designed to improve the reliability, organization, transparency and efficiency of AI-assisted work across research, documents, data, business workflows and software engineering.

The project aims to provide a unified environment for intelligent agents, modular skills, automated workflows, context management, project knowledge, security and evidence-based verification.

The framework is intended for individual users, engineering teams, researchers and organizations working with AI-powered tools.

It is designed as a general-purpose framework rather than a solution limited to a specific industry or programming language.

## Project Vision

Modern AI development environments provide powerful capabilities, but complex projects introduce additional challenges:

- Incomplete instruction processing
- Context limitations
- Loss of session continuity
- Repeated or duplicated work
- Unverified implementation claims
- Inconsistent project documentation
- Excessive token consumption
- Insufficient regression testing
- Unsafe automated operations
- Difficult multi-project management

AreXoN AI Framework aims to address these challenges through modular architecture, reproducible workflows and independent verification mechanisms.

## Development Status

BP01 (`0.1.0a1`) was accepted and merged; its [development pre-release](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.1)
preserves original artifacts and **PARTIAL** qualification. [Closure](docs/reports/bp01-acceptance.md).

BP02 (`0.1.0a2`) was accepted and archived in its [Pre-release](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.2);
[closure](docs/reports/bp02-acceptance.md) retains PARTIAL and all limits.

BP03 (`0.1.0a3`) was accepted, merged and preserved in its
[Pre-release](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3);
[closure](docs/reports/bp03-acceptance.md) preserves PARTIAL and all limits.

BP04 candidate **0.1.0a4** implements admitted private project SQLite state,
immutable CAS revisions, operation/audit journal, historical rights intake and
metadata-only backup/isolated restore APIs. The separately admitted operator CLI
supports init plan/apply, doctor/status project and task decision. It does not
prepare tasks, restore native sessions, deliver instructions or execute extensions.
[Technical API](docs/development/bp04.md), [results](docs/reports/bp04.md),
[installation](docs/user-guide/installation.md), [project state guide](docs/user-guide/project-state.md).
Windows state/source operations remain unavailable; runtime and stdin metadata are
independent. Host/native/vendor qualification and retained-object recovery remain
limited; **overall PARTIAL**.

The accepted basis remains one local core/C01–C09,24 record kinds,22 interfaces,
nine SQLite tables and18 ADRs. Full Foundation/MVP and BP08 qualification remain
open. BP05–BP08 are NOT_RUN. Stop before BP05 owner acceptance.

---

## Planned Capabilities

The following names are historical concept areas, not approved module boundaries.
Use the [unified catalog](docs/research/unified-capabilities/unified-capability-catalog.md)
for current normalized behaviors, overlap, priorities and acceptance criteria.

| Component | Purpose | Status |
|---|---|---|
| Core Engine | Central framework management | Planned |
| Skill Manager | Modular skill discovery and management | Planned |
| Agent Manager | Specialized AI agent configuration | Planned |
| Agent Orchestrator | Multi-agent coordination | Planned |
| Workflow Engine | Repeatable development workflows | Planned |
| Hook Engine | Automated lifecycle checks | Planned |
| Smart Reader | Large instruction and document processing | Planned |
| Context Engine | Context selection and optimization | Planned |
| Memory Engine | Persistent project knowledge | Planned |
| Evidence Engine | Verifiable execution evidence | Planned |
| Verification Engine | Independent result validation | Planned |
| Quality Gate | Release and deployment qualification | Planned |
| Recovery Engine | Checkpoints and session recovery | Planned |
| Security Engine | Permissions and security controls | Planned |
| Benchmark Engine | Reproducible performance evaluation | Planned |
| Token Monitor | Context and token usage analysis | Planned |
| Project Manager | Multi-project organization | Planned |
| Compatibility Engine | AI environment adapters | Planned |
| Update Manager | Controlled updates and rollback | Planned |
| System Doctor | Environment diagnostics | Planned |
| Dashboard | Central graphical management interface | Planned |

---

## Architecture

The framework is intended to follow a modular and extensible architecture.

```text
AreXoN AI Framework
│
├── Core
│
├── Intelligence
│   ├── Skills
│   ├── Agents
│   └── Orchestration
│
├── Automation
│   ├── Hooks
│   ├── Workflows
│   └── Tools
│
├── Knowledge
│   ├── Context
│   ├── Memory
│   └── Instruction Reader
│
├── Reliability
│   ├── Evidence
│   ├── Verification
│   ├── Quality Gates
│   └── Recovery
│
├── Security
│   ├── Permissions
│   ├── Validation
│   └── Auditing
│
├── Integrations
│   └── AI Environment Adapters
│
├── Management
│   ├── Projects
│   ├── Dashboard
│   ├── Updates
│   └── Diagnostics
│
└── Evaluation
    ├── Tests
    ├── Benchmarks
    └── Metrics
```

This architecture is conceptual. The [Stage 04 proposal](docs/architecture/system-design/system-architecture.md) combines overlapping responsibilities into nine logical owners within one local core, with optional adapters and explicit trust boundaries. The owner accepted it as the specification basis; runtime qualification remains NOT_RUN. This historical sketch is not the authoritative component boundary.

---

## AI Integrations

The framework is intended to support multiple AI development environments through independent adapters.

| Environment | Development Priority |
|---|---|
| OpenAI Codex | Primary target |
| Claude Code | Planned |
| Gemini CLI | Planned |
| Cursor | Under consideration |
| GitHub Copilot | Under consideration |
| OpenCode | Under consideration |
| Local AI Models | Under consideration |

Compatibility will be documented only after successful technical qualification.

## Target Platforms

| Operating System | Status |
|---|---|
| macOS | BP01 actual local/CI cases; broader qualification PARTIAL |
| Windows | BP01 CI matrix; exact-head results and limitations in PR snapshot |
| Linux | BP01 CI matrix; exact-head results and limitations in PR snapshot |

---

## Installation

Successful BP04 PR Actions runs publish the original pure-Python wheel and
sanitized results (30-day retention), with accepted BP01–BP03 preserved in their
Pre-release above; building from reviewed source is also
supported. There are **zero third-party Python runtime dependencies**. Use admitted
CPython 3.12.16+, 3.13.18+ or 3.14.11+ within those branches; the recommended candidate
is 3.14.11. No global installation, shell activation or client configuration change.

Follow the exact [build/install/uninstall instructions](docs/user-guide/installation.md).
The first qualified entrypoint is the absolute admitted interpreter `-I -S` plus
installed bootstrap. No normal console-script alias, automatic update or generic
platform installer is advertised yet.

## Usage

Using that exact installed entrypoint as logical `arexon`:

```text
arexon --version
arexon doctor runtime
arexon status runtime
arexon --format json doctor runtime
arexon --format jsonl status runtime
arexon update inspect
```

[Usage and exit codes](docs/user-guide/usage.md) describe actual behavior. Diagnostics
report the running OS/architecture/Python; JSON uses the closed BP01 envelope 2.0.
`skills/agents list|show` additionally inspect explicit stdin metadata. Reader
pages, activation/run, workflows/token/client operations remain UNSUPPORTED.
BP04 state operations require the [reviewed operator host](docs/user-guide/project-state.md);
the ordinary bootstrap denies project access. Runtime-only commands never initialize
SQLite or start a background process.

## Security

Security is a core engineering requirement.

The project aims to implement:

- Least-privilege access
- Explicit permission boundaries
- Secret protection
- Controlled automated execution
- Dependency validation
- Configuration isolation
- Secure update mechanisms
- Audit trails
- Deployment safeguards
- Recovery and rollback procedures

Security claims will require documented implementation and verification.

## Testing and Benchmarks

The project will use reproducible testing and evaluation procedures.

Planned evaluation metrics include:

- Task completion accuracy
- Instruction compliance
- Context completeness
- Token consumption
- Execution time
- Regression frequency
- Recovery effectiveness
- Verification accuracy
- Security control effectiveness
- Installation reliability

Comparisons with other frameworks will be based on documented methodologies and reproducible evidence.

Stable1.0 requires the [ECC functional parity gate](docs/development/ecc-parity-gate.md),
with all1644 source entries accounted for in the [progress ledger](docs/reports/ecc-parity-progress.csv),
and the preregistered three-arm comparative benchmark. No performance superiority is claimed at the current development stage. The [proposed benchmark methodology](docs/research/unified-capabilities/benchmark-methodology.md) defines controlled tasks, repetitions, admission, independent grading and failure reporting; all experiments remain NOT_RUN.

---

## Documentation

The [Stage 05 technical specification](docs/specification/stage-05/README.md) and [readiness report](docs/specification/stage-05/implementation-readiness.md) define exact contracts and eight small implementation packages. Specification qualification remains PARTIAL; BP01 implements the narrow CLI slice, while native compatibility remains NOT_RUN.

The [Stage 04 architecture guide](docs/architecture/system-design/README.md) and [progress report](docs/reports/stage-04.md) document the current proposal, ADRs, full allocations and limits.

The [Stage 03 research guide](docs/research/unified-capabilities/README.md) links the normalized catalogs, full source accounting, ECC/competitive matrices, specialist ecosystem proposal, licensing decisions and validation instructions. The [progress report](docs/reports/stage-03.md) records limits and evidence.

The documentation will grow alongside the implementation.

Planned documentation includes:

- Installation Guide
- Quick Start
- User Guide
- Architecture Reference
- Configuration Reference
- Skills Reference
- Agents Reference
- Hooks Reference
- Workflow Reference
- Integration Guide
- Developer Guide
- API Reference
- Security Guide
- Benchmark Methodology
- Troubleshooting
- Migration Guide
- Frequently Asked Questions

English will be the primary documentation language, with Polish documentation planned where practical.

---

## Roadmap

The authoritative stage sequence is in [ROADMAP.md](ROADMAP.md):

| Stage | Scope |
| --- | --- |
| 00 | Project Foundation & Qualification — accepted and merged in [PR #2](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/2); qualification limits retained |
| 01 | Comprehensive ECC Audit — [v2.2.3 research baseline](docs/research/ecc-v2.2.3/README.md), PARTIAL qualification |
| 02 | Comprehensive Competitive AI Ecosystem Research — [source baseline](docs/research/ecosystem-2026-12/README.md), PARTIAL |
| 03 | Unified Functional Capability Matrix — accepted / merged PR #5, PARTIAL retained |
| 04 | System Architecture Design — accepted / merged PR #6, PARTIAL retained |
| 05 | Technical Specification — accepted / merged PR #7; PARTIAL retained |
| 06 | Implementation Foundation — BP01–BP03 accepted; BP04 candidate implemented; BP05–BP08 NOT_RUN |

See the [Stage 00 report](docs/reports/stage-00.md),
[development workflow](docs/development/workflow.md) and
[research plan](docs/planning/stages-01-06.md). The architecture above is conceptual;
core implementation requires completed audits and approved design/specification.
BP01 provides the limited owned runtime installation described above; full framework/client compatibility and benchmark superiority remain unqualified.

---

## Engineering Principles

- Evidence before claims
- Security by design
- Quality before quantity
- Modular and maintainable architecture
- Transparent development
- Reproducible results
- Comprehensive documentation
- Responsible AI automation
- Backward compatibility where practical
- Continuous improvement

## Contributing

Community feedback, technical discussions and constructive contributions are welcome.

Start with [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) and the existing issue and pull request templates. For the current contributor workflow and CI limits, read the [development guide](docs/development/workflow.md).

## License

This project is licensed under the MIT License.

Third-party components remain subject to their respective licenses and attribution requirements.

## Acknowledgements

AreXoN AI Framework recognizes the contributions of the wider open-source AI and software development community.

External projects and dependencies will be documented and credited wherever applicable.

---

<div align="center">

## AreXoN Labs

**Build · Automate · Verify · Improve**

Building reliable and accessible open-source AI technologies.

[GitHub Profile](https://github.com/AreXoN-Labs)

</div>

Product progress: [87-capability register](docs/reports/capability-progress.md), with separate implementation and functional qualification status. BP04 SQLite compatibility and integrity review remain open; no qualification promotion.
