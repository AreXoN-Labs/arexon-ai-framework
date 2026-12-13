# Planned repository structure

[repository-layout.csv](repository-layout.csv) assigns every planned path to C01–C09.
The paths below are a specification; no production tree is created in Stage 05.

```text
src/
  arexon_bootstrap.py        C09 qualified pre-policy entrypoint
  arexon/
    __init__.py              no startup side effects
    core/ contracts/         C01 IDs, ports, errors, closed records
    cli/ adapters/codex/     C08 composition, rendering, inert handoff
    policies/                C02 grants, trust, rights, publication admission
    readers/ context/        C03 source snapshots, hierarchy, pages, cache/budgets
    extensions/              C04 skills/agents/manifests/dependency plans
    workflows/               C05 tasks, decisions, original procedural recipes
    state/                   C06 SQLite, owned objects, checkpoints/reconciliation
    evidence/ verification/ telemetry/   C07 shared assurance/observation model
    installation/            C09 ownership, doctor, future lifecycle plans
tests/
  unit/ integration/ contract/ security/ negative/ recovery/
  regression/ installation/ compatibility/ performance/ e2e/
  fixtures/                 original synthetic data; no real credentials
resources/                  only original admitted examples/metadata
tools/build/                admitted build/release tooling, never runtime imports
docs/                       architecture, specification, users and evidence
```

C01 depends on no concrete service. Domain services use C01 abstract ports;
C08 composes concrete services. Split files by these responsibilities, not by
replicating an engine for each command. Current specification/architecture validators
stay under docs and are not imported by the future app. Native/worker/UI modules
appear only when their separately authorized packages exist; empty future trees
need not be scaffolded prematurely. Test fixture code is never production startup.
