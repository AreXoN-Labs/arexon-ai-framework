# Requirements traceability and dependency allocation

All **88 accepted records** are allocated: 87 potential product behaviors plus one
explicit upstream-branding exclusion. [requirements-traceability.csv](requirements-traceability.csv)
records exact accepted JSON-record digest, source locator/revision, original decision,
cohort/criteria/grants/qualification, accountable owner, prerequisite owner components, ports, ADRs
and proposed acceptance case. The `prerequisite_owner_components` column is derived only from accepted prerequisites; it is not the full runtime collaboration graph. Runtime collaborations are the separately declared port owners/consumers and sequence diagrams. No full target behavior, native support or code reuse
is inferred from an implemented source component or a similar name.

The full accepted catalog remains in its immutable source, with every underlying
ECC/component/evidence/license mapping. Architecture links to that complete record,
not an abbreviated new copy that loses origins. Existing KEEP/IMPROVE/REPLACE/REMOVE/
ADD/INTEGRATE/DEFER/RESEARCH are retained independently from the new architecture
dispositions: CORE_CONTRACT, OPTIONAL_INTEGRATION, FUTURE_EXTENSION and EXCLUDED.
None is a runtime PASS. The single exclusion preserves factual source attribution
while excluding another product's exclusive commercial branding.

[334 dependency allocations](dependency-allocation.csv) retain every accepted
prerequisite, exact source-row identity and consumer/prerequisite owner. Within-
component dependencies remain acceptance contracts; cross-component edges use
abstract ports and injected services. They are not automatic package imports,
OS-process boundaries or evidence that all later release candidates are feasible.
The declared code-import proposal is a separate acyclic graph in components.json.

Additional reconciliation registers:

- [28 innovation views](innovation-allocation.csv): overlapping contracts, not
  28 modules or claims of worldwide novelty.
- [21 specialist families](package-allocation.csv): source status/identity and
  demand-driven package contract, preserving all underlying topic origins.
- [69 potential compatibility cells](compatibility-allocation.csv): complete
  accepted source records and NOT_RUN, without unsupported native claims.
- [30 owner architecture areas](owner-area-allocation.csv): combined under nine
  logical owners, not a component per area.
- [18 owner scope groups](owner-scope-register.csv): maps every numbered task area
  to its design/verification/report location.
- [17 Foundation/MVP contracts](foundation-mvp-plan.csv) and [88 proposed
  acceptance cases](acceptance-test-plan.csv): exact criteria, owners and order.

Input accounting and referential validation can PASS in their bounded scope while
semantic design, feasibility, rights and implementation remain PARTIAL/NOT_RUN.
Independent review must challenge the allocations and cross-boundary failure paths,
not only count rows. Owner acceptance remains the Stage 04 exit gate.
