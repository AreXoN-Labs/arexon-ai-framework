# Foundation implementation backlog

Status: **PLANNED_NOT_STARTED**. No production module or command exists yet.
The machine authority is [implementation-backlog.csv](implementation-backlog.csv);
original full criteria remain in [requirements-traceability.csv](requirements-traceability.csv).
Package-local delivery is distinct from full UCF closure, which also requires all
original criteria/prerequisites and BP08 integrated confirmation.

## BP01 — Trusted installable CLI skeleton

**Goal:** Install a local-built admitted wheel into a new owned environment and run qualified absolute entrypoint for --version, doctor runtime, status runtime. No DB, project read, model or global change.

**Dependencies:** None; BP01 closes no UCF by itself.

**Candidate completion:** None; BP01 closes no UCF by itself.

**Owned implementation paths:** src/arexon_bootstrap.py;src/arexon/__init__.py;src/arexon/cli/;src/arexon/installation/;pyproject.toml;tests/installation/;tests/security/

**Logical components:** C01;C08;C09

**Contracts:** OperationEnvelope;InstallReceipt;AuditEvent

**Acceptance:** Local wheel metadata/RECORD, exact interpreter/bootstrap/import-root identity, rejected cwd/PYTHONPATH/site-hook canaries, JSON output and clean uninstall.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Remove only unchanged owned app files; preserve environment/user files and record failed install, no state migration.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## BP02 — Immutable source identity, typed contracts and policy

**Goal:** Implement exact record/byte identities and pre-invocation validation, scoped default-deny grants and safe source handles before effects.

**Dependencies:** BP01

**Candidate completion:** UCF-053;UCF-006;UCF-019

**Owned implementation paths:** src/arexon/core/;src/arexon/contracts/;src/arexon/policies/;src/arexon/readers/snapshot.py;tests/contract/;tests/security/

**Logical components:** C01;C02;C03

**Contracts:** Project;Source;Artifact;Permission;OperationEnvelope

**Acceptance:** All frozen schema fixtures and domain negatives, wrong revision/digest, attempted grant import, malformed input prevents callback and per-OS safe path evidence in actually claimed scope.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Revert app package only; no unrelated source mutation or persisted grant replay.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## BP03 — Hierarchy, discovery and portable package metadata

**Goal:** Resolve declared synthetic hierarchy and full applicable sources; validate original portable bundle identities with executable resources disabled.

**Dependencies:** BP02

**Candidate completion:** UCF-051;UCF-010;UCF-011

**Owned implementation paths:** src/arexon/readers/;src/arexon/extensions/;tests/unit/;tests/contract/

**Logical components:** C03;C04

**Contracts:** Instruction;Source;Skill;Agent;Extension;AdapterCapabilities

**Acceptance:** Missing/unknown override, conflicting scope, duplicate/alias, invalid path/version/rights and undeclared resource fixtures; discovery never executes code.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Revert metadata/index versions; invalidate affected derived plans, no global uninstall.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## BP04 — Project SQLite state, journal and rights intake

**Goal:** Create owned v1 store with exact PRAGMAs, source/operation identity, rights records and strict project isolation.

**Dependencies:** BP03

**Candidate completion:** UCF-059;UCF-067;UCF-069

**Owned implementation paths:** src/arexon/state/;src/arexon/evidence/;src/arexon/policies/rights.py;tests/recovery/;tests/integration/

**Logical components:** C01;C02;C06;C07

**Contracts:** Project;Evidence;AuditEvent;DecisionRecord;InstallReceipt

**Acceptance:** DDL/foreign-key/CAS/generation/duplicate-idempotency/backup checks, two synthetic projects, busy conflicts, missing optional module and unknown schema remain explicit.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Stop writes; verify pre-migration copy and owned artifacts before restoring to isolated namespace; never reactivate old grants automatically.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## Exact Foundation accounting

| Requirement | Candidate package | Original acceptance |
| --- | --- | --- |
| UCF-006 | BP02 | Reject malformed input before invocation; distinguish validation errors from execution errors; produce versioned typed result/error envelopes Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-010 | BP03 | List all applicable synthetic instruction sources in deterministic order for each adapter fixture; unresolved effective overrides block a completeness claim Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-011 | BP03 | Validate a versioned bundle manifest compatible with the studied format where applicable; unknown mandatory fields and undeclared executable resources fail intake Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-019 | BP02 | Evaluate explicit resource/action grants with default denial and explainable decisions; a retrieved instruction, skill or tool result cannot elevate its own authority Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-051 | BP03 | Resolve synthetic source hierarchy deterministically with scope and conflict records; external source text cannot override owner or host authority; unknown precedence stays unresolved Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-053 | BP02 | Snapshot identity includes repository/revision/path/blob/content digest and observation scope; changed working bytes or wrong revision are rejected without output mutation Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-059 | BP04 | Record task/source/action/result/environment/time/limits and link artifacts by digest; distinguish planned, started, completed, failed and unexecuted states without fabricating success Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-067 | BP04 | Record exact components/artifacts/licenses/notices/model/data/service boundaries; unknown or restrictive rights block reuse/redistribution while independently designed behavior remains a separate decision Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-069 | BP04 | Assign explicit project identity/trusted roots and scope state/evidence/configuration; project switch cannot read or modify another project's private fixture without a grant Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |

All other capabilities retain their accepted owner/decision/future boundary. The first useful full offline scenario is a synthetic document/data/business/software task with page provenance, task plan, actual deterministic checks, distinct review and a fail-closed gate; no native model is necessary.
