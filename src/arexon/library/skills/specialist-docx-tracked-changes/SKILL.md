---
name: specialist-docx-tracked-changes
description: "Review Word revisions without silently accepting or discarding edits."
license: MIT
---

# Review Word revisions without silently accepting or discarding edits.

## Activation

Use when a DOCX contains tracked insertions, deletions or comments. Do not use for rewriting revision history or asserting the identity of a revision author. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the requested review state: preserve markup, accept selected revisions or produce a clean comparison copy. Inventory comments separately because accepting text revisions does not necessarily resolve comments.

2. Inspect inserted and deleted text together to understand the resulting meaning. Handle changes spanning table cells, field codes or paragraph boundaries carefully rather than deleting matching XML fragments blindly.

3. Apply only the agreed revision decisions with available approved tools. Keep a separate original and record ambiguous or unsupported revision types that the chosen tool cannot preserve accurately.

4. Compare both the intended final text and the retained markup state. Reopen in an appropriate consumer where available; a plain-text export cannot establish that the revision structure survived.

## Acceptance

- Each requested decision has an observable resulting text and markup state.
- Unsupported revisions and unresolved comments are not silently erased.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
