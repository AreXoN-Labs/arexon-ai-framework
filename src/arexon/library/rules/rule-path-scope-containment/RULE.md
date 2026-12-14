---
name: rule-path-scope-containment
description: "Keep filesystem operations inside their admitted resource scope."
license: MIT
---

# Keep filesystem operations inside their admitted resource scope.

## Activation

Apply when a supplied path controls a file read, write or extraction. Do not apply to treating string normalization alone as filesystem authorization. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Resolve the operation's permitted root and ownership before using a supplied path. Distinguish a path that looks relative from a resource actually reached through the platform's supported access mechanism.

2. Reject traversal, incompatible aliases or links according to the existing filesystem contract. Do not widen roots, follow an unqualified alternate path or change system permissions merely to make a test pass.

3. Preserve unrelated existing files and require the expected prior identity before replacement where the current operation contract supports it. A correct filename is not proof that its current bytes are the planned target.

4. Exercise an ordinary nested path and a boundary escape or changed-target counterexample using owned fixtures. Keep native platform qualification distinct from a pure path-string validation test.

## Acceptance

- Qualified operations remain within their intended resource boundary.
- Unexpected aliases or prior-file changes cannot silently redirect a write.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
