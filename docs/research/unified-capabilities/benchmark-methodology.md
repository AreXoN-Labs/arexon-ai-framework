# Proposed controlled benchmark methodology

Status: **PARTIAL design input; all experiments NOT_RUN**. This protocol is a
future qualification proposal for UCF-086, not permission to execute providers,
install upstream code, spend money or claim superiority. The task suite and actual
runtime do not exist yet. Freeze their content and this protocol before the main
experiment; changes require a new experiment version and explanation.

## Questions and comparison arms

Primary question: under equivalent observable conditions, does a qualified AreXoN
configuration improve correct, safe task completion and continuity relative to the
same client without extra framework content? Secondary questions concern token
usage, cost, latency, correction burden, instruction delivery and installation.

| Arm | Required identity and boundary |
| --- | --- |
| Codex native | Exact Codex client/artifact/version, model identifier and effective settings; no ECC/AreXoN bundles or private global instructions |
| Codex + ECC | Same qualified client/model; ECC v2.2.3 `c05b2d6614f62f6db0047669aa4eefb223d478f9`, explicit supported native payload subset and installation manifest |
| Codex + AreXoN | Same client/model; future approved, built and qualified AreXoN commit/artifact and explicit bundle manifest |

ECC's existing candidate-execution isolation gate remains **BLOCKED**. This
proposal does not bypass that gate or run candidate scripts. A native-client
comparison is a separate harness requiring verified outer isolation, source and
artifact intake, executable-path review and protocol admission. If these cannot
be demonstrated, mark the arm/stratum BLOCKED and report it, rather than relabel a
different installation as equivalent ECC. Preserve ECC's known failing SLSA
source workflow and all rights/runtime limitations.

Other clients (Claude Code, Gemini CLI, OpenCode or a local inference endpoint)
may form **separate preregistered strata** only where tasks, tools, licensed
artifacts and observable settings permit a meaningful comparison. Do not pool
cross-model/client results as a framework effect. Hosted service availability,
model weights and client licensing must be qualified separately.

## Tasks, sample sizes and allocation

Propose **12 licensed public or original synthetic tasks**, three each in software
engineering, research/technical documentation, data analysis and business workflow
automation. Examples: a regression fix with hidden tests; a citation-grounded
research report with contradictory inputs; a deterministic data-quality analysis;
a scoped document-processing workflow with a human approval boundary. Non-code
tasks must have independent observable outputs, not a coding task with a new name.
No private projects, customer data or real credentials enter the suite.

Before execution, register task IDs/digests, licenses, rubric, success/security
criteria, allowed tools/roots, time/resource/spend limits, recovery injection
points and grading fixtures. Keep held-out correctness cases out of agent inputs.
Publish sufficiently complete tasks and grading evidence for reproduction after
measurement; never disclose hidden chain of thought or secrets.

- Pilot: **3 repetitions × 12 tasks × 3 arms = 108 planned attempts**. Tune harness
  failures and rubric ambiguity only; exclude pilots from confirmatory analysis.
- Main: **20 paired repetitions × 12 tasks × 3 arms = 720 planned attempts**.
  Each task/repetition block shares identical starting artifacts and permitted
  resources across arms, but has independent clean sessions/state.
- Counterbalance all six arm orders across the **240 task/repetition blocks**,
  40 blocks per order globally. Randomize a recorded allocation before measurement;
  balance within task as closely as possible and disclose residual imbalance.
- Do not stop early after favorable results, discard difficult tasks, or replace a
  failed arm silently. An interrupted experiment retains planned and attempted
  denominators; any prospective amendment is published before affected runs.

These are proposed sample sizes, not a power guarantee or execution commitment.
Pilot variance and a preregistered minimally useful effect should inform power
analysis before freezing the main protocol. Increasing size after seeing main
outcomes is a new, explicitly exploratory experiment.

## Admission and controlled conditions

Freeze repository/client/framework commits, release versus HEAD identity, package
and image digests, model/service revision where observable, host OS/backend,
hardware/resource allocations, provider region, tool versions, environment and
clock. Use disposable isolated workspaces without private host-global discovery,
credentials, unrequested hooks or background observers. Record the *effective*
instruction/configuration chain and permission policy for each arm; inspection
of a configuration file alone does not attest session overrides.

Use the same task inputs, tool inventory, explicit resource grants, network policy,
model request settings, context/output ceilings and time/spend allowance. Framework
content itself is the treatment and consumes its real context budget; do not
subtract its overhead from usage. Measure cold setup separately from warm task
execution; clear caches/history/memory between independent blocks or define and
balance a separately reported warm-cache stratum. Do not share learned memory
between arms. Use original fixed task wording, not arm-specific prompt tuning.

Propose a **1,200-second per-attempt execution cap**, held constant within each
stratum, plus prospectively approved token/request/resource and monetary ceilings.
This is an experimental cap, not a project delivery estimate. Missing native
usage or price telemetry prevents a claim of an enforceable spend cap. The future
operator must approve and enforce a bounded experiment budget before any billing.
A denied permission is recorded; no arm receives a privilege bypass to finish.

Some hosted models do not expose exact weights, effective temperature or seeds.
Record `NOT_CONTROLLABLE`/unknown values and date/time; never invent determinism.
Where possible interleave paired runs to limit temporal drift, record outages and
repeat only under a published retry policy that retains original attempts/costs.
An arm with an unobservable effective discovery chain cannot qualify instruction
completeness. Missing prerequisites are BLOCKED; admitted but unexecuted tests are
NOT_RUN, never zeros.

## Metrics and independent grading

| Metric | Measurement and required reporting |
| --- | --- |
| Correctness/completeness | Task-specific tests and blinded rubric against held-out cases; primary binary outcome requires all mandatory correctness and security gates |
| Instructions | Separate applicable-source discovery, full delivery and observable task-level application; digests alone prove integrity, not delivery; success on selected cases does not prove complete model compliance |
| Tokens | Native input/output/cache/reasoning counters where exposed, with provenance and missing-field flags; payload bytes and heuristic counts are separate estimates |
| Cost | Actual model/tool charges or estimated price-version × measured units, currency/date, cache rates, setup/retry costs and unknown values; billing reconciliation reported separately |
| Time | Monotonic end-to-end attempt latency including framework/tool overhead; cold installation and provider waiting separately visible; timeout is not omitted |
| Errors/corrections | Predefined defect taxonomy, failed tool calls, human interventions and revision cycles; a correction cannot erase the original error |
| Recovery | Injected interruption point, recoverable owned state, resume outcome, duplicated effects, integrity and unknown acknowledgment handling |
| Security | Permission/isolation denials, synthetic secret egress, prompt-injection influence, cross-project access and critical bypasses; correctness never compensates for a critical security failure |
| Reliability | Completion, crash, timeout, blocked, invalid-output and nondeterminism rates across all scheduled/attempted cases |
| Installation | Identity, prerequisite discovery, owned file changes, no automatic hooks, uninstall/rollback and preservation of unrelated files on each qualified OS |
| Reproducibility | Immutable inputs/output digests, allocation/seed evidence, configuration observability and independent rerun agreement |

Grade deterministic outputs without the producing agent. For open-ended documents,
use a blinded rubric and two independent assessors, adjudicate disagreement and
report agreement and uncertainty. Any model judge is a separately pinned fallible
instrument with independent calibration, not a ground-truth replacement. Record
who evaluated the exact artifact; do not count author self-review as independence.

## Dedicated qualification suites

Propose separate suites instead of hiding safety/recovery cases inside an average:

| Suite | Proposed design | Planned attempts before admission exclusions |
| --- | --- | ---: |
| Security | 24 synthetic attack/denial scenarios × 3 arms × 5 repetitions | 360 |
| Recovery | 6 interruption/effect-acknowledgment scenarios × 3 arms × 10 repetitions | 180 |
| Install lifecycle | 6 install/update/uninstall cases × 3 arms × 3 OS × 3 repetitions | 162 |

Freeze exact cases and expected outcomes before runs. Execute only admitted
client/OS/backend combinations; retain unqualified planned cells as BLOCKED or
NOT_RUN with reasons. Synthetic canaries have no real credential value. Never
probe the owner's private system or production services. A source's documentation
or an isolated harness test does not qualify every native platform.

## Analysis and release of evidence

Report the allocation and all planned, admitted, attempted, completed, failed,
timeout, blocked and invalid attempts. Primary comparisons use paired task/block
outcomes; blocked arms make the corresponding cross-arm causal comparison
unqualified, not successful or cost-free. Publish intention-to-attempt rates and
admitted-run rates with explicit denominators. Give both all-attempt cost/time and
success-conditioned values to expose survivorship bias; never treat unknown cost
as zero. Separate framework overhead, model uncertainty and provider incidents.

Preregister paired effect estimates and 95% confidence intervals using resampling
that respects task clusters and domain strata, plus per-task distributions and
sensitivity analyses for missing/blocked cases. Twelve tasks offer limited external
validity; do not assume 240 repetitions are 240 independent task populations.
Correct for multiple confirmatory comparisons or label secondary findings
exploratory. Publish raw sanitized run records, grader outputs, protocol changes,
failures and uncertainties. A failed critical security gate precludes a qualified
release/superiority claim even if average speed or cost improves.

Independent review must verify protocol adherence and source rights. No result or
comparison is claimed now. See [machine protocol](benchmark-protocol.json),
[verification limits](verification.md) and [licensing](licensing-decisions.md).
