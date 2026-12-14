---
name: specialist-http-cache-semantics
description: "Implement correct HTTP revalidation and variants. Use when HTTP clients or servers use ETags, freshness or Vary-based representations."
license: MIT
---

# Implement correct HTTP revalidation and variants

## Activation

Use when HTTP clients or servers use ETags, freshness or Vary-based representations. Do not use for treating arbitrary application memoization as standards-based HTTP caching.

## Procedure

1. Identify which request attributes select a representation and which responses are cacheable under the current API. Keep cache freshness separate from authorization and representation identity.

2. Implement validators and conditional requests consistently. A not-modified response reuses the previously stored representation while updating only the metadata permitted by the response contract.

3. Include declared Vary dimensions in cache lookup and preserve explicit no-store behavior. Avoid assuming that one URL always identifies one language, encoding or negotiated representation.

4. Exercise stale revalidation, changed validators and conflicting request variants. Verify response bodies and metadata after a not-modified result rather than returning an empty body as the cached value.

## Variant and failure path

An ETag can be weak or strong, with different comparison semantics for conditional operations. Apply the operation-specific rule and avoid using a weak validator as a byte-exact integrity digest.

## Acceptance

- Variant tests cannot return one negotiated representation for a different request variant.
- Revalidation preserves the right stored body, and explicit non-storage directives are respected.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
