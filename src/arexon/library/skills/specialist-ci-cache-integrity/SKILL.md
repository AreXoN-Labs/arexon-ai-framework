---
name: specialist-ci-cache-integrity
description: "Reuse CI caches only when dependency, toolchain and trust boundaries remain compatible."
license: MIT
---

# Ci Cache Integrity

## Activation
- Use when a CI pipeline restores dependencies or build outputs from shared cache state.
- Do not use for assuming cache hits prove artifact correctness or authorization.

## Procedure
1. List cached paths and identify which outputs are executable or can affect compilation. Bind cache compatibility to relevant lockfiles, toolchain, platform and transformation versions rather than a broad branch label alone.
2. Separate trusted producer scopes from untrusted pull-request inputs and inspect restore-key fallbacks. A less-specific key must not import stale or attacker-controlled executable state into a protected job.
3. Exercise a cold build, a valid hit and changed dependency/toolchain fixtures. Compare the resulting artifact identity and required checks; cache reuse cannot replace integrity validation or make skipped tests count as passing.
4. Document write permissions, eviction and failure behavior. Corrupt or incompatible caches should lead to an explicit miss or rejected restore, not weakened checks or hidden dependency downloads. Report measured time/storage effects separately from functional correctness and any unobserved hosted-runner behavior.

## Acceptance
- Changed compatibility inputs cannot reuse an invalid executable cache entry.
- Cold and qualified warm builds preserve required artifact/check outcomes with cache provenance visible.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
