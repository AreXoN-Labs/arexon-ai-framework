---
name: rule-css-overflow-content-access
description: "Fix CSS overflow without hiding required content or focus."
license: MIT
---

# Fix CSS overflow without hiding required content or focus.

## Activation

Apply when layout corrections use clipping or global overflow suppression. Exclude an intentionally clipped decorative region.

## Execution

Locate the actual intrinsic size or containing-block constraint first. Preserve wrapping, scrolling or logical minimum sizes where content must remain accessible. A screenshot without scrollbars is not successful if keyboard focus, long values or essential controls moved outside the reachable viewport.

## Verification

Check long content, a narrow container and keyboard focus at the affected edge using available interface tools.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
