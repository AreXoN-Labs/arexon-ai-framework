---
name: specialist-http-pagination
description: "Make API pagination stable and bounded. Use when HTTP list endpoints expose cursors, page sizes or resumable result traversal."
license: MIT
---

# Make API pagination stable and bounded

## Activation

Use when HTTP list endpoints expose cursors, page sizes or resumable result traversal. Do not use for client-side slicing of a permanently fixed small collection.

## Procedure

1. Define result ordering and a tie-breaker before selecting offset or cursor pagination. Identify whether the list is a snapshot or can change while a client traverses it.

2. Bind cursors to relevant filters, ordering and version assumptions. Reject incompatible or malformed cursors rather than silently restarting traversal and appearing to return a complete result.

3. Bound page size and response work. Specify empty-page and end-of-list signals separately, especially when filtering or concurrent changes can produce an empty intermediate page.

4. Exercise equal sort keys, inserted or removed records between pages and a cursor reused with different filters. Accumulate identifiers independently to detect duplicates and omissions under the promised consistency model.

## Variant and failure path

A live list cannot generally promise a fixed snapshot without retaining snapshot state or a stable version boundary. State the actual guarantee and test that guarantee rather than implying universal no-omission behavior.

## Acceptance

- Traversal tests demonstrate stable ordering and the declared duplicate/omission policy.
- Cursor drift, invalid page sizes and incomplete traversal remain distinguishable from a valid final page.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
