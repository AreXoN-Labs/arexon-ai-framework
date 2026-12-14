---
name: specialist-http-content-negotiation
description: "Align HTTP negotiated representations. Use when APIs or clients support multiple media types, languages or content encodings."
license: MIT
---

# Align HTTP negotiated representations

## Activation

Use when APIs or clients support multiple media types, languages or content encodings. Do not use for adding format negotiation when one explicit representation is sufficient.

## Procedure

1. List the supported representation dimensions and which request headers select them. Distinguish the requested media type from the encoding applied to the response bytes.

2. Parse acceptable values and priorities with the project existing HTTP facilities. Define explicit behavior for unsupported types instead of silently returning a representation the caller cannot parse.

3. Set response Content-Type, charset and variation metadata consistently. Keep errors parseable under their documented contract, including failures encountered before a preferred representation is selected.

4. Exercise absent headers, weighted alternatives, unacceptable types and encoded bodies. Verify decoded content and cache variation together so negotiation cannot produce a mismatched or incorrectly reused representation.

## Variant and failure path

A wildcard preference does not necessarily override an explicit rejection with zero quality. Use the actual negotiation rules supported by the chosen framework and test conflicting alternatives rather than guessing from header order.

## Acceptance

- Supported alternatives return matching headers and bytes with deterministic selection.
- Unsupported or rejected representations fail explicitly and cannot contaminate another cached variant.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
