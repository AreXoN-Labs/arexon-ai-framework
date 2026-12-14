---
name: procedure-memory-source-invalidation
description: "Invalidate project memory derived from a changed or withdrawn source."
license: MIT
---

# Invalidate project memory derived from a changed or withdrawn source.

## Activation

Use explicitly when caller-supplied source versions or allowed memory scope change. Do not use for reading unrelated project files or learning global rules from private transcripts. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Use ProjectMemory in src/arexon/context/memory.py with the current project and permission-scope binding. Register explicit source IDs, versions and digests before remembering derived items and their transformation provenance.

2. Update changed sources through set_source or withdraw unavailable sources through withdraw_source. Preserve targeted invalidation of dependent entries and descendants while retaining unaffected valid entries.

3. Use forget for explicit deletion requests and observe invalidated derived items before search or export. Do not recreate forgotten facts from a stale cache or assume a restored JSON snapshot carries persisted grants.

4. When reloading caller-managed snapshots, supply current sources and scope to from_snapshot. Report deterministic retrieval misses and stale entries honestly; this memory mechanism does not authenticate source claims or infer semantic truth.

## Acceptance

- Changed or withdrawn sources invalidate their derived memory lineage.
- Unrelated valid entries remain reusable without crossing project or permission scope.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
