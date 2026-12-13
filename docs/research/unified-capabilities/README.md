# Unified functional capability matrix

Overall status: **PARTIAL**. This Stage 03 baseline reconciles accepted Stages
00–02 into proposed observable requirements. It is not framework implementation,
functional parity, compatible runtime support, a final architecture or a release.

The closed input universe is **128 accepted files / 10865 records** at
`dbbf23a95dd5f9a1418d12312e875de5d20cd713`: 10732 mapped and 133 explicitly
excluded from the feature denominator, with no unaccounted record. Accounting PASS
is separate from semantic completeness PARTIAL. The catalog has **88 entries**:
**87 target candidates plus one excluded upstream-branding behavior**. Commands,
source files, personas, aliases, configurations and packages are not counted as
independent product functions merely because they exist.

## Read the proposal

- [Unified capability catalog](unified-capability-catalog.md) and its complete
  [JSON records](capability-catalog.json): behavior, problem/use cases, sources,
  dependencies, permissions, risks, rights, effort, tests and acceptance criteria.
- [Normalization method](normalization-method.md), [source traceability](source-traceability.md),
  [ECC parity](ecc-parity.md) and [competitive matrix](competitive-matrix.md).
- [Gap analysis](functional-gap-analysis.md), [innovation candidates](innovation-candidates.md),
  [specialist package ecosystem](skill-agent-ecosystem.md) and [compatibility](compatibility.md).
- [Priorities](implementation-priorities.md), [dependencies](dependency-analysis.md),
  [licensing decisions](licensing-decisions.md), [benchmark methodology](benchmark-methodology.md)
  and [architecture design input](architecture-design-input.md).
- [Limits](research-limitations.md), [completeness](completeness.md),
  [verification](verification.md) and [independent review](review.md).

Classification: KEEP 6, IMPROVE 48, REPLACE 3, REMOVE 1, ADD 5, INTEGRATE 9,
DEFER 12, RESEARCH 4. These are authored decisions about the target requirements,
not inherited ECC triage or code-reuse permissions. The owner's current Stage 03
instruction explicitly expands earlier five-way triage to eight decisions.

No third-party implementation, skill prompt or test code is copied. The original
stdlib tools here validate research records; they are not framework modules.
All target execution, parity, compatibility and benchmarks remain **NOT_RUN**.
Stage 04 requires owner acceptance of this baseline before design work begins.
