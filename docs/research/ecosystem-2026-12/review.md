# Independent research review

Observed: 2026-12-13 UTC. **PASS for publication of the explicitly bounded Stage 02
source baseline; no open blocking review findings. Overall research qualification
remains PARTIAL.** This is a separate AI reviewer, not the author, a human GitHub
approval, a runtime red team or a legal clearance.

## Reviewed scope and identity

Read-only working-tree proposal against main
`9d0eddebec417df847011e8f2dcf2d731c2d7ec7` on
`research/stage-02-ecosystem`: collective research documents, all 41 project
profiles, provenance/evidence/manifest registers, capability catalog/mappings,
original validator, stage reports and root progress documents. Final proposal
identity is the enclosing commit plus the PR's verified head; a review note cannot
embed its own final commit SHA.

Source snapshots are the 43 revisions in source-provenance.json. The reviewer used
public-source research data, never private reports/installations, and executed no
external source, installer, model, service or upstream test. The author delegated
review only; the reviewer did not edit, commit or publish.

## Findings and closure

| Severity | Finding | Resolution verified by reviewer |
| --- | --- | --- |
| P2 | Codex app-server JSON-RPC section did not prove CAP-037 plugin extension contracts | Removed that mapping; app-server remains an architectural interface observation |
| P2 | Langfuse telemetry dashboard did not prove CAP-003 agent control plane | Removed that mapping; observability/cost capabilities retained within their boundaries |
| P2 | MCP specification/Registry root terms were incorrectly simplified to MIT | Profiles, mappings and collective licensing now state the Apache-2.0 transition, non-spec CC-BY-4.0 documentation and earlier unconsented MIT contributions |
| P3 | Codex instructions/tests.rs was not classified as test source | Corrected file kind and per-profile count to five; all remain NOT_RUN |

Initial method review also identified native Codex and ACP/A2A coverage asymmetry,
current-source/successor changes, incomplete family selection and component license
traps. The author added specific source paths/projects and disclosed sampling and
deferred successors. Final counts reconcile to 50 concepts and 115 mappings.

## Independently observed checks

- **PASS:** original validator with selected source cache: 41 projects, 43 repos,
  457 files, 50 concepts and 115 mappings.
- **PASS:** all 457 file bytes match pinned-tree Git blobs; 43 tree SHAs reconcile,
  no truncated trees, 186363 enumerated blob paths.
- **PASS:** 896 license-path locators and 45 manifest/evidence links reconcile;
  selected manifest JSON fields agree with source.
- **PASS for finite scan scope:** 73 outgoing paths, no detected private paths or
  credential patterns. Final staged/commit scan remains the author's publication gate.
- The five negative validator cases were reviewed from the recorded results;
  the reviewer independently reproduced the positive case, not all five negatives.

## Remaining limits

Review found no remaining blocker for publishing this bounded research. It does
not prove complete ecosystem/component semantics, all licenses, production safety,
platform compatibility, instruction compliance or comparative performance. D/I/S/T
and sampling limits remain explicit. External tests/benchmarks are NOT_RUN;
transitive/model/dataset/artifact rights and semantic completeness remain PARTIAL.
Final PR CI and content/history checks must still be observed at the published head.
