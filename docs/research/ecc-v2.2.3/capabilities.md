# Functional capability matrix

The machine-readable [functional matrix](functional-matrix.csv) is the research
ledger. Every row has an ID, category, source locator, decision, rationale,
artifact/declaration state, execution state and uncertainty. Per-component
technical fields are in [component-inventory.csv](component-inventory.csv), and
all supporting paths remain in [file-inventory.csv](file-inventory.csv).

Granularity is explicit: canonical skill/agent/command/rule/module artifacts,
embedded hook/MCP definitions, install selections, Node/Rust command entries,
Python parser interfaces and all non-test executable resource units. Aliases, configurations and their runtime implementations can
represent the same user behavior. Counts are ledger records, not independent
product features or test coverage. Translation/adapter/profile copies are file
coverage, not extra canonical skills. A script symbol list is not an exhaustive
semantic catalog of every internal helper behavior.

| Decision | Research interpretation |
| --- | --- |
| KEEP | Preserve the useful optional capability as a research candidate; no automatic reuse/install authorization |
| IMPROVE | Preserve purpose with explicit contracts, capability/permission boundaries, portability and negative verification |
| REPLACE | Change the mechanism or isolate provider-specific coupling behind a neutral interface |
| REMOVE | Exclude upstream-specific commercial/brand identity from an independent framework |
| ADD | Consider a missing qualification/design requirement; this does not assert absolute absence of any upstream fragment |

Default per-family decisions are disclosed in `reproduce_inventory.py`: this is
an initial research triage, not a final bespoke architecture decision for every
component. The ledger records that uncertainty. Special cases cover provider
coupling and upstream branding. Stage 03 must refine generic family rationales
into accepted requirements after Stage 02; no final architecture is inferred here.

Coverage includes skills/agents/hooks/commands/rules, orchestration, MCP/plugins,
tools/scripts/installers, context/memory/sessions/recovery, security/evidence,
verification/testing/benchmarks/token estimates, configuration, integration,
documentation, CI/CD, updates, packaging and portability. The completeness report
accounts for additional root directories, including Rust/Python and media pipelines.

Proposed ADD requirements are semantic prompt qualification, a rights/provenance
register, reproducible comparative token/correctness evaluation and synthetic
public/private leakage fixtures. Existing partial mechanisms are acknowledged;
these are research opportunities, not implemented AreXoN features.
