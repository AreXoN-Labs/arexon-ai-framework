---
name: rule-output-completion-status
description: "Report completion from observed required work rather than a convenient status label."
license: MIT
---

# Report completion from observed required work rather than a convenient status label.

## Activation

Apply when an adapter emits a result, exit code or qualification summary. Do not apply to declaring whole-stage failure solely because unrelated future scope remains open. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the required work for the specific profile and the evidence that each part completed. Keep local, platform and distribution scopes separate so unrelated acceptance gates are not merged accidentally.

2. Make missing required work, cancellation, blocked prerequisites and uncertain effects visible. A diagnostic report should survive failure, but writing that report is not equivalent to completing the operation it describes.

3. Use N/A only under an already defined applicability rule. Do not convert a required skipped or unexecuted test into PASS merely because all remaining tests succeeded.

4. Exercise success, incomplete evidence and a falsely declared success through the public output boundary. Check exit status and diagnostics together, preserving useful partial results without misleading callers.

## Acceptance

- The reported status matches the completed requirements of its named scope.
- Missing evidence cannot produce an unconditional success result.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
