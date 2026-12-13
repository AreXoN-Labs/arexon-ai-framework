# Accepted input and specification traceability

[input-manifest.json](input-manifest.json) freezes all 243 tracked files (45,290,571
bytes) at accepted merge `c60c788aa66162c705ad80d1a16205461b10bcd5`, including full
Stage 00–04 catalogs, evidence, matrices, reviews, rights and limitations. Each
entry retains path/mode/Git blob/raw SHA256/bytes. No selective summary replaces
these original inputs. Source tests verify actual Git blobs, not mutable paths.

[requirements-traceability.csv](requirements-traceability.csv) accounts for all 88
accepted records: 87 target candidates plus one justified branding exclusion. It
preserves the full architecture-row hash, owner, decision, cohort, original criteria,
port/record links and candidate package or future/excluded boundary. Accepted source
qualifications remain unchanged. [334 prerequisites](dependency-traceability.csv),
[28 innovation views](innovation-traceability.csv), [21 package families](package-traceability.csv),
[22 ports](port-contracts.csv) and [18 ADRs](adr-adoption.csv) each bind exact full
accepted row hashes. These are counts of different record kinds, not additive
unique product capabilities. Requirements are not components.

All 9 Foundation and 8 MVP requirements have a candidate completion package;
remaining target behaviors retain versioned future boundaries and original
classifications. Prerequisite owner lists are not exhaustive runtime collaborators.
BP08 closes no new UCF itself; it verifies integrated original criteria before any
candidate is qualified. Native/client/OS/license restrictions still apply.

## Verification

Run `python3 -B docs/specification/stage-05/validate_spec.py` in a checkout with the
accepted base Git objects. It validates immutable input identity, full mapping
cardinality/hashes, frozen schemas/examples/ports, package order/exact 17 candidates,
profiles and future-test statuses. The finite checker does not establish semantic
completeness of every design sentence or certify the future implementation.
