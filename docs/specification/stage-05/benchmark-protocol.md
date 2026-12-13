# Stage 05 benchmark execution protocol

Status: **PARTIAL design; all runs NOT_RUN; ECC candidate execution BLOCKED**.
The accepted [Stage 03 protocol](../../research/unified-capabilities/benchmark-methodology.md)
and [machine protocol](../../research/unified-capabilities/benchmark-protocol.json)
remain normative research input. This document fixes implementation interfaces,
not a benchmark result or authorization to install/run untrusted code or spend.

## Immutable experiment contract

Before any run, register an original licensed task pack, held-out graders and
protocol digest, exact client/model/effective discovery, framework source/build,
image/runtime/OS/backend, tool inventory, allowed files/network, grants, time/spend
limits and clean-state strategy. No private/global instructions, keys, transcripts
or learned cross-arm memory may enter the pack. Freeze all arms and randomization
before measurement. A changed artifact/protocol creates a new experiment identity.

The three paired arms are Codex alone, the same Codex with ECC v2.2.3 at
`c05b2d6614f62f6db0047669aa4eefb223d478f9`, and the same Codex with a future
approved built AreXoN artifact. Exact native executable/ambient MCP/hooks and whole
process-tree outer isolation must pass before any native arm runs. A handoff-only
fixture is not a native Codex comparison. Unknown configuration makes the relevant
comparison unqualified; preserve blocked cells and reasons. Other model/client
configurations are separate strata, never pooled as a framework effect.

Retain the proposed 12 tasks across four genuine domains, pilot 3 repeats per
arm/task (108 attempts) and main 20 paired repeats (720 attempts), six balanced arm
orders and fresh sessions. Pilot results are excluded from main; freeze power/
minimally useful effect decisions before main. Separate security (360), recovery
(180) and installation (162 planned cells) suites retain their admission exclusions.
No favorable early stopping or removal of difficult tasks/failed retries.

## Per-attempt artifacts

Each run stores immutable Task/Source/Artifact IDs, AdapterCapabilities, exact
Permission observation scope, AuditEvents, every TokenMeasurement and independent
TestResult/VerificationResult. The manifest binds raw output digests and all trial,
retry, child and grader IDs. No chain-of-thought capture is needed. Privacy and
rights checks precede any public export; publish sanitized source/output/graders
sufficient for reproducibility and explain unavoidable redactions.

Measure monotonic wall_ns including framework overhead, CPU user/system_ns and
peak RSS_bytes using an admitted fresh child/process-tree collector, sampling
interval, unit conversion and completeness. Unsupported or incomplete child
observation is null/partial, never silently zero or a whole-tree claim. Cold setup,
warm execution, model waiting and deterministic checks are separate scopes. Record
correctness, mandatory instruction coverage, errors, retries, human intervention,
recovery integrity/duplicate effects and security violations with full denominators.

Native input/output/cache/reasoning counters use [the token contract](token-efficiency-specification.md),
including event deduplication/cumulative deltas/reset/parent overlap. Estimates stay
separate. Unknown telemetry cannot support token-saving/hard-spend claims. All
framework, retry, auxiliary-agent, judge and warm-up costs are visible. Report actual
billing separately from price-version estimates, with currency/date/missing values.

## Analysis and release

Primary success requires every mandatory correctness/security/coverage criterion.
An ECO arm that omits work fails, even if it is cheaper. Grading is independent,
blinded and task-specific; open-ended outputs use two assessors plus adjudication.
Report paired effects and 95% task-cluster/domain-aware intervals, per-task results,
all planned/admitted/attempted/success/timeout/blocked/failed denominators and missing
sensitivity. Correct multiple confirmatory comparisons; label exploration. Include
all-attempt and success-conditioned time/cost. No supremacy or percent savings can
be asserted before actual qualified runs and independent protocol review.
