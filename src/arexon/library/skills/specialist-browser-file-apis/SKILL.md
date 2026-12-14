---
name: specialist-browser-file-apis
description: "Own browser file handles and object URLs. Use when web interfaces read selected files, create downloads or preview binary content."
license: MIT
---

# Own browser file handles and object URLs

## Activation

Use when web interfaces read selected files, create downloads or preview binary content. Do not use for assuming browser file selection grants arbitrary filesystem access.

## Procedure

1. Identify whether input is a File, Blob, directory handle or streamed response. Define the user-selected scope and keep file metadata separate from actual verified content.

2. Use bounded reads or streams appropriate to the operation instead of loading an unbounded file for a small preview. Keep cancellation and parse failure visible to the user.

3. Create object URLs only while a consumer needs them and revoke them at the owning lifecycle boundary. Avoid revoking before a download or preview has acquired its bytes.

4. Exercise empty files, malformed content, replaced selection and component teardown. Verify the currently selected file drives the result so late completion from an old file cannot update a new preview.

## Variant and failure path

A File object represents selected content but not necessarily a durable filesystem identity. Do not promise future write-back unless the approved browser handle and permission flow actually support it, and report unsupported behavior.

## Acceptance

- Previews and downloads use the intended bytes within explicit memory and ownership limits.
- Object URLs and pending reads are released correctly, and stale selection results cannot replace current content.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
