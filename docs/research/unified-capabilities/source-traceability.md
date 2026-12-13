# Source traceability register

[Source traceability](source-traceability.csv) accounts for every one of the 10865
frozen records. It contains input namespace/path/logical locator, original ID,
canonical record digest, normalized entity type, disposition, relation/rationale,
target IDs, source projects/revisions/locators and preserved qualification fields.
The [input manifest](input-manifest.json) gives the underlying immutable file identity.

10732 records are MAPPED and 133 EXCLUDED from independent-feature counting.
Exclusions include assets, navigation/table metadata, research/governance support
and upstream-exclusive branding. Each retains identity and an explanation of where
it is consumed. Excluded does not mean nonexistent, valueless or safe to delete.
Mapped metadata/support likewise does not prove an implemented target behavior.

[Mapping edges](mapping-edges.csv) supplies many-to-many role semantics. Catalog
`origin_locators` resolves through this register using its `evidence_record_ids`;
this avoids repeating thousands of identical URLs while retaining all locations.
Primary source component/document/schema/test examples also carry their own pin/path.

The baseline source pins remain ECC v2.2.3
`c05b2d6614f62f6db0047669aa4eefb223d478f9` and all 43 independently pinned repository
snapshots in the accepted Stage 02 provenance. Source-code SHAs, package versions,
release metadata and installed artifacts are different identities. Earlier tag
history is metadata only, never mixed into behavioral findings.

Reconstruct and validate without a source installation:

```bash
python3 docs/research/unified-capabilities/validate_matrix.py --repo .
python3 docs/research/unified-capabilities/test_matrix.py
```

A full Git history containing the frozen base is required. A ZIP or shallow clone
without that commit cannot qualify the input check; tools do not fetch/install
anything automatically. These commands execute only original research validation,
not ECC, competitor modules, fixtures, model calls, hooks or installers.
