# Stable 1.0 ECC functional parity gate

**Mandatory before Stable1.0. Current gate BLOCKED; runtime parity NOT_RUN.**
The accepted ECCv2.2.3 source revision remains
`c05b2d6614f62f6db0047669aa4eefb223d478f9`. The original
[1644-row matrix](../research/unified-capabilities/ecc-functional-parity.csv) remains
unchanged. [Implementation progress](../reports/ecc-parity-progress.csv) accounts for
every original row and preserves source/trace/capability identity.
**1644 source records are not 1644 distinct product capabilities.** Aliases, component
variants, documentation and repeated implementations keep their source mappings.

Each valuable normalized behavior must have one independently qualified route:
implemented AreXoN equivalent; verified pinned integration; justified and tested
replacement; or explicit owner-accepted exclusion. A research REMOVE decision,
package association, metadata declaration or passing schema test is insufficient.
An alias can share a canonical behavior's evidence only with an explicit mapping;
no row disappears and no unrelated entry inherits a PASS from a broad UCF association.

For each route record exact AreXoN/ECC/client/model/platform versions, actual positive
and negative tests, limits, current evidence/artifact hashes and independent review.
Exclusions bind the exact normalized scope/source-row list and owner acceptance
reference; a self-declared CSV label is not authenticated approval. Keep licensed
integration/code reuse separate from independently authored equivalent behavior.

The repository command `python3 -B tools/check_ecc_parity.py` validates structural
source coverage/provenance and candidate evidence paths. `--release` **fails closed
(exit6)**: BP08 runtime evidence admission and final comparative qualification have
not been implemented. This is a maintainer acceptance control, not a new engine,
production verification system, or a mechanism to turn supplied PASS strings into
trusted evidence. Update candidate associations at each package; promote only after
real independent qualification is implemented and observed.

Stable1.0 additionally requires the preregistered three-arm comparative benchmark,
all mandatory security/instruction/completeness gates and resolved supported-platform
release blockers. No token reduction can compensate for missing required work.
No stable tag/release may be published while these gates are unqualified. Current
Pre-releases retain PARTIAL, blocked cells and required skipped tests.
