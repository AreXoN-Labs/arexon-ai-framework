---
name: rule-reference-link-base
description: "Resolve documentation links under the intended reader base."
license: MIT
---

# Resolve documentation links under the intended reader base.

## Activation

Apply when a document or directory moves or heading anchors change. Exclude fetching private or external targets merely because a link exists.

## Execution

Inspect relative file links, reference definitions and renderer-generated heading anchors together. Preserve code examples that intentionally show a path rather than linking it. Do not assume a repository browser and a rendered documentation site resolve the same base or duplicate-heading slug.

## Verification

Check affected local destinations and supported anchors with the existing renderer or source rules; external availability stays separately qualified.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
