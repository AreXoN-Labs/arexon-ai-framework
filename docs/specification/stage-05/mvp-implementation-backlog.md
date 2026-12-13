# MVP implementation backlog

Status: **PLANNED_NOT_STARTED**. No production module or command exists yet.
The machine authority is [implementation-backlog.csv](implementation-backlog.csv);
original full criteria remain in [requirements-traceability.csv](requirements-traceability.csv).
Package-local delivery is distinct from full UCF closure, which also requires all
original criteria/prerequisites and BP08 integrated confirmation.

## BP05 — Smart Reader, portable task interface and metadata checks

**Goal:** Deliver ordered original pages in declared transport scope, prepare non-code and code task records, reject unsafe metadata and stale sources.

**Dependencies:** BP04

**Candidate completion:** UCF-052;UCF-001;UCF-012

**Owned implementation paths:** src/arexon/readers/;src/arexon/context/;src/arexon/cli/;src/arexon/workflows/task.py;tests/e2e/

**Logical components:** C03;C04;C05;C08

**Contracts:** Instruction;Source;Task;ContextPlan;CacheEntry;Skill;Agent

**Acceptance:** Truncation/missing/reordered/changed pages, codepoint boundary, unknown native delivery, hash-not-delivery, non-code and code fixtures, cache invalidation and no paid call.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Invalidate affected plans/receipts, preserve source files and unaffected valid historical observations.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## BP06 — Independent review, recipes, gates and configuration trust

**Goal:** Record distinct author/reviewer assurance, original research/document/business recipes, scoped completion gates and digest-bound config trust.

**Dependencies:** BP05

**Candidate completion:** UCF-060;UCF-014;UCF-043;UCF-044

**Owned implementation paths:** src/arexon/verification/;src/arexon/workflows/recipes/;src/arexon/policies/trust.py;tests/negative/;tests/e2e/

**Logical components:** C02;C05;C07

**Contracts:** VerificationResult;Evidence;Workflow;Task;Permission

**Acceptance:** Self-review/fake receipt/stale scope rejects qualification; missing required evidence stays incomplete; config mutation rejects old trust; no recipe execution implied.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Invalidate gate/trust eligibility; retain history and original content; app rollback does not erase reviews.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## BP07 — Publication privacy and scoped efficiency accounting

**Goal:** Scan exact outgoing content/history in preview, enforce unchanged mandatory work across four profiles, show native/estimated/unavailable counters honestly.

**Dependencies:** BP06

**Candidate completion:** UCF-068

**Owned implementation paths:** src/arexon/telemetry/;src/arexon/context/profiles.py;src/arexon/policies/publication.py;tests/security/;tests/regression/

**Logical components:** C02;C03;C07

**Contracts:** TokenMeasurement;BudgetReservation;ContextPlan;CacheEntry;AuditEvent

**Acceptance:** Synthetic secret/path canaries, interruption/redaction, missing telemetry null, cache/reasoning subsets, duplicate/cumulative/reset/retry/child counters and unknown price cap negatives.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Disable export eligibility and retain scoped sanitized diagnostics; do not delete unrelated user reports or alter model/client config.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## BP08 — Integrated offline slice and release qualification

**Goal:** Qualify delivered 9 Foundation/8 MVP scope on actually tested runtime/OS; publish a useful offline quickstart and exact support table.

**Dependencies:** BP07

**Candidate completion:** None; BP08 verifies integration and release qualification of prior candidates.

**Owned implementation paths:** tests/installation/;tests/compatibility/;tests/performance/;tests/e2e/;docs/;release-artifact-manifest.json

**Logical components:** C01;C02;C03;C04;C05;C06;C07;C08;C09

**Contracts:** All 24

**Acceptance:** Clean install/use/uninstall, all mandatory tests/CI, independent exact-artifact review, full notices/supply-chain intake, CPU/RSS/time and honest untested cells.

**Required evidence:** Exact source/artifact/runtime/OS, command, expected/observed artifacts/status, negative results, review and privacy/license scan

**Rollback:** Revoke/retract affected artifact through reviewed workflow; preserve state, provide scoped compatible rollback, no silent schema downgrade.

Tests: applicable package rows in [test-plan.csv](test-plan.csv), plus original AT criteria. Each package gets a focused PR, exact-artifact independent review, required repository CI and privacy/license scan. Failure blocks its dependent closure, not unrelated later research.

## Exact MVP accounting

| Requirement | Candidate package | Original acceptance |
| --- | --- | --- |
| UCF-001 | BP05 | Accept a non-code document-analysis task and a code task through the same command contract; reject unknown flags and unauthorized actions; emit evidence-linked exit status Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-012 | BP05 | Reject invalid names, paths, incompatible schema and missing required license/provenance references; syntactic PASS never claims task correctness Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-014 | BP06 | Provide original research, documentation and business-analysis recipes with inputs, outputs, evidence and stop conditions; label procedural guidance separately from runtime enforcement Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-043 | BP06 | Reject completion when required evidence is missing, stale, mismatched or failed; preserve PARTIAL/BLOCKED/NOT_RUN and allow owner decisions only with recorded scope Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-044 | BP06 | Bind trust to canonical source/content digest and explicit capabilities; changed configuration requires re-evaluation; read-only discovery does not activate it Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-052 | BP05 | Require ordered full-page delivery evidence including original text boundaries; missing/truncated/changed pages reject completeness; hashes alone never prove delivery or compliance Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-060 | BP06 | Record distinct author/reviewer identity and reviewed artifact version; changed reviewed content invalidates approval scope; manual and automated reviews retain their limits Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |
| UCF-068 | BP07 | Scan exact outgoing content/history and synthetic privacy fixtures without printing suspected secrets; finite detection limits and manual review scope remain explicit Independent review observes the exact artifact/source/client/platform versions; all mandatory relevant tests pass in the claimed scope, with unresolved scopes retained. |

All other capabilities retain their accepted owner/decision/future boundary. The first useful full offline scenario is a synthetic document/data/business/software task with page provenance, task plan, actual deterministic checks, distinct review and a fail-closed gate; no native model is necessary.
