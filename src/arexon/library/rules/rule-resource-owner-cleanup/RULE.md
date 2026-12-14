---
name: rule-resource-owner-cleanup
description: "Release owned resources without closing borrowed resources."
license: MIT
---

# Release owned resources without closing borrowed resources.

## Activation

Apply when code acquires or transfers a lifetime-sensitive resource. Do not apply to closing a caller-owned handle as an incidental cleanup convenience. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the owner of every handle, iterator, buffer or connection touched by the operation. Record transfer points so cleanup responsibility is clear on success and each failure path.

2. Place release around the scope that actually acquires the resource. Do not rely on garbage-collection timing when the interface promises prompt observable closure or a finite outstanding-resource count.

3. Preserve the primary failure if cleanup also fails, while making incomplete release visible. Cleanup must not claim to roll back unrelated effects or swallow a required cancellation signal.

4. Test early return, failed acquisition after another resource and abandoned iteration where relevant. Verify that owned resources close exactly once and borrowed resources remain usable by their original caller afterward.

## Acceptance

- Owned resources are released on the exercised success and failure paths.
- Borrowed resources retain their intended lifetime and availability.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
