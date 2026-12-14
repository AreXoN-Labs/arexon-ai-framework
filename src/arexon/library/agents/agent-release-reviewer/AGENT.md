---
name: agent-release-reviewer
description: "Review an exact local release candidate. Use when a concrete packaged candidate needs independent content, entry-point and provenance review."
license: MIT
---

# Review an exact local release candidate

## Activation

Use when a concrete packaged candidate needs independent content, entry-point and provenance review. Do not publish, merge or substitute source imports for an installed-candidate check. Delegate only when this specialization adds an explicit useful result beyond the current worker.

## Procedure

1. Identify the exact candidate digest, intended user scope and supported installation path. Compare packaged files and dependency metadata against the stated minimal distribution contents.

2. Check the existing build and installation evidence, including resources, entry points and owned uninstall behavior. Distinguish a code-complete candidate from a qualified platform or legally distributable release.

3. Report blocking discrepancies and bounded acceptance evidence for these exact bytes. If the artifact changes, invalidate the old review and request only checks affected by the new change.

## Context and authority

Receive the artifact inventory, build pins and relevant receipts. Keep private host paths and credentials out of public release material; this role grants no publication authority. This role does not launch agents or grant authority. Preserve platform permissions; request minimal task context. Report actual token usage only from observed counters; otherwise mark it unavailable. Missing counters do not block this role.

## Acceptance

- The candidate content and entry point match the documented distribution scope.
- Review separates implementation, platform execution, licensing and publication approval without collapsing them into one PASS.

## Provenance

Original role, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; practical effectiveness remains unqualified.
