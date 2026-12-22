<div align="center">

<img src="./banner.png" alt="AreXoN AI Framework" width="100%">

# AreXoN AI Framework

Optional local support for AI-assisted work, developed by AreXoN Labs under the MIT license.

</div>

AreXoN develops portable instructions, bounded project context, source-cited
memory and verifiable results. In the Lite architecture, Codex continues to
execute the task natively. AreXoN supplies local support when useful and records
only the measurements it can observe.

The [Codex project guide](docs/user/codex-project.md#installer-opt-in-development-candidate)
describes the installer-wide automatic integration candidate and its native trust requirements.
Fresh POSIX installer setups can show the checked integration status before
a model turn. The qualification record separates interactive Mac evidence,
Windows lifecycle tests and the remaining Windows automatic startup gate.

## Why Lite

In the earlier benchmark configuration, the model browsed the catalog and
prepared guidance before starting the task. In the 27-trial baseline, the earlier
configuration used more parent tokens and generally took longer, with a
small difference in the behavioral quality checks. Lite keeps task execution in Codex and makes AreXoN
a source of focused help.

A trusted project can request a bounded packet of required guidance and
relevant optional material from the 840-resource library. The local selector
routes requests through LIGHT, SMART or DEEP. The optional memory returns
source-checked facts and suppresses stale content. A controlled Codex trial
confirmed delivery and use of a current citation. The monitor reads native
session evidence without requesting model turns. Codex remains available
when optional support is unavailable.
[Controlled memory and context evidence](docs/reports/lite-three-arm-pilot.md#controlled-cited-memory-proof)

Lite reduces execution overhead rather than available capabilities. This
describes the design of the reviewed Lite build. Configuration and platform
limits still apply, and the published BP03 package predates Lite. See the
[local rule-validation measurements](docs/reports/lite-efficiency-evidence.md#unchanged-rule-graph) for the scope of the latest component result.

| In an existing Codex project | Native Codex | Codex with ECC | Codex with AreXoN Lite |
| --- | --- | --- | --- |
| Execution and guidance | Codex owns execution, approvals and native project guidance. | ECC adds configurable guidance and integrations on the chosen client. | Codex keeps execution and approvals. AreXoN adds bounded local selection, optional cited memory and passive telemetry. |
| Evidence baseline | Codex CLI 0.179.0 for the retained macOS observations. | ECC 2.2.3, configured per fixture. | Local macOS a10 development candidate, with scope pinned to each reported trial. |

[Architecture and measured results](docs/architecture/arexon-lite.md) · [Detailed technical comparison and evidence](docs/architecture/codex-ecc-lite-comparison.md) · [Multi-client readiness assessment](docs/architecture/multi-client-readiness.md) · [Isolated MCP pilot](docs/user/claude-mcp-pilot.md)

## Choose a version

| Channel | Verified state |
| --- | --- |
| Published pre-release | [`v0.1.0-alpha.3`](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3), Python package `0.1.0a3`. Installable BP01–BP03 build with runtime inspection and supplied skill and agent metadata. |
| Development | `0.1.0a10.dev0` is the development base. The local builder adds a source label and records the exact wheel and source digests. The [Lite review stack](docs/reports/public-status.md#version-channels) includes project-local Codex support, the 840-entry catalog, optional cited memory and passive telemetry. |
| Verified local installation | A controlled macOS arm64 installation of Lite `0.1.0a10.dev0+gf72094e5b0b5`. The earlier a10 build `0.1.0a10.dev0+g8eda4013d72c` is the immediate rollback target. The a9 installation is also retained. [Local rollout evidence](docs/reports/public-status.md#controlled-local-a10-rollout) |

GitHub Releases is the source for published archives. There is no stable
release, and the published BP03 package predates Lite. For available behavior
and current limits, see the [package and qualification record](docs/reports/public-status.md).
The [local task verification trial](docs/reports/sm01-local-qualification.md#isolated-owner-attested-task-trial)
records a stale-file refusal and a durable completion using independent human attestation.

## Try the published Alpha

Follow the [installation guide](docs/user-guide/installation.md) to verify and
install the archive with the tool from its exact release tag. Run these commands
from the `v0.1.0-alpha.3` checkout with `PYTHON` set to the absolute path of your
admitted interpreter and `AREXON_APP` set to the installed application directory.

```sh
"$PYTHON" -I -S -B "$AREXON_APP/arexon_bootstrap.py" --version
"$PYTHON" -I -S -B "$AREXON_APP/arexon_bootstrap.py" --format json doctor runtime
"$PYTHON" -I -S -B "$AREXON_APP/arexon_bootstrap.py" --format json skills list --input - < resources/examples/bp03/skills.json
```

These commands reported `0.1.0a3` and returned `OK` for both inspections in the
released-wheel smoke test on macOS arm64 with CPython 3.14.11. The skills example
inspects supplied metadata. [Usage and lifecycle limits](docs/user-guide/usage.md)

## Use the local Lite development build

Start with the [Lite user guide](docs/user-guide/lite-start-here.md) for platform
choices, first launch, troubleshooting and project recovery.
The [first-release onboarding contract](docs/planning/lite-public-delivery.md#first-release-onboarding-contract)
sets the acceptance gate for installer-led integration and ordinary Codex
startup without per-project AreXoN setup commands.

The [local macOS quick start](docs/user/quickstart.md) covers the exact build
inputs, lifecycle and opt-in support. The [project integration guide](docs/user/codex-project.md)
covers the interactive Codex CLI, project-local MCP, disconnect and native
resume. Public GitHub archives remain on Alpha 3.

The [native project discovery preview](docs/user/codex-project.md#native-project-discovery-preview)
documents an operator-observed startup suggestion, exact-folder trust and
same-session enrollment in Codex CLI 0.179.0, and rebind after a local move.

## macOS arm64 guided installer

The [portable installer guide](docs/user-guide/portable-lite-delivery.md) covers
macOS Intel, Windows x64, and Linux x64 and arm64 development packages. See the
[qualification record](docs/reports/lite-release-readiness.md) for what was
verified on hosted runners, what was checked on macOS, and the remaining
public release gates. The [pilot evidence](docs/reports/lite-three-arm-pilot.md)
records the three-arm runs, the controlled memory proof and the limits of those observations.

The [macOS arm64 guide](docs/user-guide/macos-lite-delivery.md) describes the
guided ZIP and authenticated one-command Terminal intake. Both use the same
per-user lifecycle and obtain pinned Python directly from its publisher.
Project registration, cited memory and the dashboard remain optional. Setup can
obtain the verified OpenAI Codex terminal components when Codex is absent.
The installed uninstaller previews application removal and preserves project
data by default.
See the [delivery checklist](docs/planning/lite-public-delivery.md) for trusted
publisher setup and current qualification. A separate [native PKG wrapper](docs/development/release-artifacts.md#native-graphical-setup-wrapper)
packages the same setup files for graphical installation trials.

## Architecture and evidence

- [Lite execution, catalog, memory and telemetry](docs/reports/public-status.md#lite-execution)
- [Optional native skill, MCP permissions, and local runtime migration](docs/development/hybrid-qualification.md)
- [Performance Dashboard, selection, and local startup measurements](docs/development/performance-intelligence.md)
- [Capability register and local qualification](docs/reports/public-status.md#capability-register-and-qualification)
- [Tests, historical benchmark results and measurement limits](docs/reports/public-status.md#tests-and-performance)
- [Private local history, UTC token attribution and resource evidence](docs/development/performance-intelligence.md#indexed-history)
- [Optional support evidence and a proposed nine-session comparison](docs/development/performance-intelligence.md#reading-mcp-adoption-evidence)
- [Roadmap](ROADMAP.md), [changelog](CHANGELOG.md) and [technical design](docs/architecture/system-design/system-architecture.md)
- [Contributing](CONTRIBUTING.md), [security reporting](SECURITY.md) and [MIT license](LICENSE)
