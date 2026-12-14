---
name: procedure-release-check
description: "Inspect and qualify an exact local candidate. Use for a built local candidate whose contents and user entry point need acceptance."
license: MIT
---

# Inspect and qualify an exact local candidate

## Activation

Use for a built local candidate whose contents and user entry point need acceptance. Do not publish or require unrequested platform qualification before a bounded local release decision. Blueprint only; current authority still applies.

## Procedure

1. Pin the candidate digest, supported local profile and expected distribution contents. Reuse unchanged build and runtime evidence rather than rebuilding a working runtime without a reason.

2. Inspect packaged modules, resources, entry points and actual third-party payloads. Compare rights and notices against what ships, not every image loaded by an operating-system process.

3. Install only through the already authorized owned lifecycle into an appropriate local destination. Exercise the actual entry point independently of repository imports.

4. Check installation conflict, uninstall preservation and any changed upgrade behavior. Keep failures diagnostic and do not convert required skipped checks into aggregate success.

5. Obtain independent review of the exact candidate and summarize accepted scope. Treat publication and broader platform support as separate decisions from this local qualification.

## Acceptance

- Candidate contents and installed behavior agree with the declared local profile.
- Receipts, preservation checks and independent review refer to the same exact artifact digest.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
