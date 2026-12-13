# Evidence register guide

[source-provenance.json](source-provenance.json) records canonical repositories,
full commit/tree SHAs, observed UTC, default branch, archived/pushed metadata and
separate release/API license observations. API metadata is a dated observation;
code/docs/license behavior is pinned to source, not a mutable homepage.

[evidence-register.csv](evidence-register.csv) has one entry for each selected file:
evidence ID, project/source ID, source SHA/path, blob SHA, SHA-256, bytes/lines,
evidence type and immutable URL. Empty files have file-level links, not invalid
line anchors. This proves selected content identity, not complete semantic review.

[capability-catalog.csv](capability-catalog.csv) defines 50 distinct concepts and
[capability-implementations.csv](capability-implementations.csv) contains 115
project mappings with precise sections/symbols, dependencies, limits, status,
license boundary and possible use. D/I/S/T evidence levels are defined in the
methodology. Locator presence proves traceability, not the truth of every inference.
Independent semantic review and future executed tests remain necessary.

[manifest-observations.json](manifest-observations.json) contains 45 selected
manifest observations including declared direct/dev/optional requirements where
parseable. Go requirements are recorded as declarations. Dynamic metadata,
workspace indirections and transitive resolution remain limits.
[license-locations.csv](license-locations.csv) lists 896 candidate license/notice
paths without inferring their terms from names.

[research-summary.json](research-summary.json) gives internally reconciled counts;
[project inventory](project-inventory.csv) gives actual per-project depth and
selected tests; [verification](verification.md) explains what was and was not run.
Publication status, exact proposal SHA, required CI and owner gates are recorded
in the Stage 02 PR and [stage report](../../reports/stage-02.md). A committed report
cannot contain its own final commit SHA; the enclosing commit plus PR snapshot
provide that reference.
