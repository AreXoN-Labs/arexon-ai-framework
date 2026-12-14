---
name: specialist-multipart-client-contracts
description: "Encode multipart requests that servers can consume. Use when HTTP clients upload mixed fields and binary parts using multipart bodies."
license: MIT
---

# Encode multipart requests that servers can consume

## Activation

Use when HTTP clients upload mixed fields and binary parts using multipart bodies. Do not use for manual boundary construction when the existing client library already handles encoding.

## Procedure

1. List part names, repeated-field behavior and whether each part is text, JSON or raw bytes. Preserve filenames as metadata rather than using them as destination paths.

2. Let the supported HTTP library construct boundaries and Content-Type headers together. Do not set a multipart header without the exact boundary used by the encoded request body.

3. Keep file-handle ownership and request cancellation explicit. Verify whether the client streams or buffers the body, especially when redirects or authentication retries might require rewinding the source.

4. Capture a controlled outgoing request and parse it with the server-side boundary used by the project. Include empty files, non-ASCII filenames and repeated fields instead of checking only a successful status.

## Variant and failure path

A non-seekable source cannot necessarily be replayed after a redirect or retry. Disable unsupported replay through the existing client settings or expose the limitation before sending a second request.

## Acceptance

- Encoded part names, bytes and metadata match the server contract under independent parsing.
- Cancellation and retry tests preserve handle ownership and do not silently resend a truncated source.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
