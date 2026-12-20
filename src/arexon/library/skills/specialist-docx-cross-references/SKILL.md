---
name: specialist-docx-cross-references
description: "Repair Word references, captions and generated fields."
license: MIT
---

# Repair Word references, captions and generated fields.

## Activation

Use when a DOCX has broken cross-references, captions or contents entries. Do not use for replacing all fields with static text without considering future updates. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify whether each reference uses a bookmark, caption sequence, heading or external link. Map the visible reference to its actual destination before changing numbering or labels.

2. Preserve field instructions and their intended update behavior. A displayed cached value can remain plausible even when its bookmark is missing or its target moved.

3. Use the available consumer's supported field update path when possible. Inspect nested fields, section-specific numbering and references across moved figures rather than assuming one global renumber resolves every target.

4. Check a sample from every affected reference type and the first missing-target case. If fields cannot be refreshed, report cached values as unverified and provide the exact remaining update requirement.

## Acceptance

- Affected references resolve to the intended current target.
- Generated values are distinguished from stale display caches.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
