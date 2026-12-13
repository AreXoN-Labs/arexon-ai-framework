# Token efficiency specification

C03 plans context/cache; C04 selects metadata; C05 reserves bounded work; C07
reconciles usage. [Four profiles](execution-profiles.json) change optional exploration
only. All task requirements, applicable instructions, security checks, mandatory
tests and independent review remain unchanged. No token saving is claimed yet.

## Selection, cache and avoiding redundant work

Discover small skill/agent metadata first. Select a minimal versioned shortlist by
task purpose, compatibility, rights and grants; role selection never spawns agents.
Exact duplicate bytes retain scope/origin; semantic conflict needs a decision.
CacheEntry binds source set, policy/config/adapter and transform identity to
previously qualified evidence. CURRENT in imported JSON is not current authority:
perform current source/access/freshness checks. Reuse unchanged compatible results,
not stale receipts or unobserved model memory. Compare changed files/records and
lineage before rereading the whole project; do not omit a newly applicable source.

Hashing/parsing/schema checks, known assertions, dependency checks and counters use
deterministic code. Optional agents need task value, exclusive ownership, bounded
concurrency, a filtered ContextPlan and a separate child reservation. Two identical
failures stop automatic retries; another attempt needs recorded new evidence/approach.
Queue work by observed capacity rather than blanket fan-out. Default concurrency 1;
profile optional agent slots ECO 0 / BALANCED 0 / QUALITY 1 / DEEP AUDIT 2 are proposal ceilings,
not native process changes. Required review is separately reserved even in ECO.

Lossless selection affects only optional/ordinary context. Reviewed summaries retain
provenance and active constraints and cannot replace complete mandatory acquisition.
Learned/lossy compression remains disabled research. If mandatory scope/budget cannot
be satisfied, return an honest incomplete/blocked result without weakening criteria.

## Context and spend reservation

BudgetReservation records parent/operation, request/input/output/micro-cost ceilings,
required-work reservation, pricing version and observability/enforcement. Null means
unavailable, not zero. Reserve mandatory instructions/checks/review before optional
calls; parent reservations include retry and child overhead. Reconcile all attempts,
including failures/cancellation, before releasing unused capacity. Known request
limits can be enforced in core; opaque host overhead is outside that claim.

Hard token/spend enforcement is unavailable when native counters/context limits or
pricing cannot be observed/enforced. A v1 monetary reservation may become RESERVED
only with complete admitted accounting and price provenance; otherwise BLOCKED.
No hidden paid/provider fallback. Pricing artifacts use versioned source digests,
currency and integer micro-rates per stated billing unit; missing rates stay unknown.
Use exact integer arithmetic with ceiling at the final micro-unit, no binary floats
or assumed zero tool/cache price. Billing reconciliation remains separate from an
estimated charge; no model/service is mandatory for the offline core.

## Native, estimated and unavailable measurements

TokenMeasurement stores client/provider/model, source event ID, scope/attempt/parent,
epoch/sequence, aggregation kind, raw observation digest and coverage. Measured fields
are nullable native input/output/cache/reasoning counters; estimates use separate
fields and method provenance. UNAVAILABLE requires all counters and cost null.
ESTIMATE cannot populate native fields; NATIVE_OBSERVATION cannot disguise estimates.

Reconciliation algorithm:

1. Admit the exact client/event mapping and source identity; store sanitized raw
   observation before a derived total. Operator-imported numbers remain claims
   unless separately observed; never infer native use from source byte length.
2. Deduplicate by stable client/event/scope/attempt/epoch identity plus equal payload.
   Same identity with different payload is CONFLICT; missing stable event identity
   leaves DELTA observations unreconciled unless a qualified terminal uniqueness
   mapping exists. Do not silently drop a distinct real request with equal counts.
3. For CUMULATIVE, compare ordered counters in the same epoch; exact repeats add zero.
   A decrease without a witnessed reset is conflict/partial coverage, not an invented
   negative delta or automatic epoch. Out-of-order observations do not rewrite totals
   without an explicit reconciliation record.
4. Cache may be an input subset and reasoning an output subset; subtract/partition
   only when the mapping states that relationship and totals are available. Never
   add a subset twice. Unknown relationships keep totals unqualified.
5. Keep retries/failed requests and child usage. Parent/session counters may already
   include children; use parent_includes_children and scope semantics before summing.
   Unknown overlap yields PARTIAL/UNAVAILABLE aggregate, not a confident grand total.
6. Report all-attempt and successful-attempt usage/cost separately, with missing-field
   and coverage reasons. Compare profiles only under identical required work and
   correctness/security gates in future benchmarks.

Codex handoff has UNAVAILABLE native telemetry. Future exec/app-server mappings must
be pinned and tested, with opaque host/global overhead disclosed. Other clients and
local models need independent mappings; no identical capabilities are assumed.
