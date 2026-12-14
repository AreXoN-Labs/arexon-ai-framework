---
name: command-align-content-negotiation
description: "Align response bytes with negotiated HTTP metadata."
license: MIT
---

# Align response bytes with negotiated HTTP metadata.

## Activation

Use when media types, language or encoding choices disagree with actual output. Exclude adding multiple representations without a caller requirement.

## Preparation

Prepare the task context with `./arexon command command-align-content-negotiation "$TASK" --output "$NEW_JOB_DIRECTORY"`. This prepares guidance and mandatory project rules, not task execution, agent launch or new permissions. Read the selected original instructions before proceeding.

## Procedure

1. List supported representation dimensions and parse the caller preferences through existing HTTP facilities. Distinguish media type, charset and content encoding.

2. Check priority, wildcard and explicit rejection behavior. Align response headers and variation metadata with the selected bytes, including error representations.

3. Exercise absent preferences, conflicting alternatives and unacceptable types. Decode the actual body and inspect cached reuse rather than checking only the returned Content-Type.

## Acceptance

- Negotiated output has matching headers, bytes and deterministic selection.
- Rejected alternatives cannot contaminate another representation or cache entry.

Report observed completion separately from prepared context, remaining prerequisites and unexecuted checks.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream instruction text copied. Content status: CONTENT_CANDIDATE.
