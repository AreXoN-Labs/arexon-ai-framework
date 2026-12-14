---
name: specialist-file-upload-lifecycle
description: "Finalize uploads without publishing partial files. Use when backend upload handlers create temporary files and commit completed payloads."
license: MIT
---

# Finalize uploads without publishing partial files

## Activation

Use when backend upload handlers create temporary files and commit completed payloads. Do not use for processing arbitrary executable uploads or changing filesystem permissions.

## Procedure

1. Identify ownership of the incoming stream, temporary file and final destination. Define completion as validated end-of-input and successful finalization, not merely receiving the first chunk.

2. Bound accepted bytes and validate the metadata required by the existing application contract. Keep partial payloads in owned staging paths and avoid replacing an unrelated existing destination.

3. Close and release owned resources on disconnect, parser error and destination failure. Preserve a clear distinction between an abandoned temporary file and a published application artifact.

4. Exercise zero bytes, split metadata boundaries, oversized input and disconnect after a partial write. Verify both visible destinations and staging cleanup rather than relying solely on returned status.

## Variant and failure path

A client can retry after losing a completion response. Use an existing upload or operation identifier when available, and report conflicting final content rather than overwriting a previously completed file blindly.

## Acceptance

- Incomplete or rejected uploads never appear as complete application artifacts.
- Completion, retry conflict and cleanup tests preserve pre-existing user files and report any remaining owned staging data.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
