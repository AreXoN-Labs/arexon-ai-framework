---
name: specialist-artifact-supply-chain
description: "Verify an artifact's pinned identity and provenance without confusing hashes with publisher trust."
license: MIT
---

# Artifact Supply Chain

## Activation
- Use when a binary, runtime or package is proposed for reuse or distribution.
- Do not use for executing an unauthenticated verifier to establish its own trust.

## Procedure
1. Identify the exact artifact, source/release pin and expected publisher claim before downloading or executing anything. Separate content integrity, publisher authentication, build provenance and license/notice obligations.
2. Establish a trustworthy verification path independently of the artifact it is checking. A checksum delivered through the same untrusted channel cannot by itself authenticate the publisher, and a verifier must not bootstrap its authority from its own output.
3. Check the available signature, attestation or source/build evidence using already admitted tooling. Record exact inputs, trust anchors and verification limits; do not turn an unavailable signature check into a successful digest-only authenticity claim.
4. Match verified identity to the actual payload used or shipped, including transitive components where relevant. Preserve repeatable evidence and stop the affected intake when trusted verification remains unavailable. Do not bypass an earlier blocked operation or substitute a mutable latest release without new authorization and evidence.

## Acceptance
- Integrity and publisher/build-provenance claims have separate, reproducible evidence for the exact artifact.
- Unavailable trust bootstrap or changed payload cannot be labeled authenticated or silently accepted.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
