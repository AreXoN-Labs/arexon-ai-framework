---
name: specialist-yaml-config-roundtrip
description: "Change YAML configuration without hiding type or merge changes."
license: MIT
---

# Change YAML configuration without hiding type or merge changes.

## Activation

Use when a YAML configuration requires a bounded edit. Do not use for assuming YAML syntax is identical across parser versions or safe to execute. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Identify the exact parser, dialect and supported configuration schema. Keep custom tags as inert data or reject them through the existing safe loader rather than constructing arbitrary host objects.

2. Inspect anchors, aliases and merge behavior before modifying reused values. Determine whether changing one node should affect all aliases or create a deliberately independent configuration value.

3. Check scalar typing for booleans, dates, leading zeros and quoted strings. Preserve comments or key order only when the available editor can actually round-trip them; otherwise disclose the formatting loss.

4. Validate the candidate through the application's normal configuration path without activating unrelated services. Compare effective values, not just parsed syntax, and retain unresolved duplicate-key or dialect ambiguity as an error.

## Acceptance

- Effective configuration matches the intended typed values.
- Unsafe tags, aliases and round-trip limitations cannot silently change behavior.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
