---
name: specialist-archive-lossless-inspection
description: "Inspect archives with bounded extraction and preservation evidence."
license: MIT
---

# Inspect archives with bounded extraction and preservation evidence.

## Activation

Use when an archive needs inventory or a controlled content change. Do not use for executing archived files or extracting links outside an owned destination. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Inventory members, stored paths, sizes and compression methods through available approved tools. Check duplicate names, traversal components and links before extracting into a caller-owned temporary namespace.

2. Bound total expanded bytes and member counts independently from compressed size. A small archive can expand dramatically, so listing success does not establish safe extraction capacity.

3. Preserve the original and change only requested members. Record whether timestamps, permissions, ordering or compression must remain exact; ordinary repacking rarely guarantees byte-identical archive representation.

4. Compare required member bytes and inventory after repacking, without executing payloads. Report unsupported encryption or metadata preservation separately rather than dropping those properties to obtain an opening archive.

## Acceptance

- Required members retain exact intended bytes inside the allowed extraction scope.
- Expansion bounds and unsupported archive properties remain explicit.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
