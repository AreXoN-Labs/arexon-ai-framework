---
name: specialist-git-review
description: "Review the exact Git change and ownership context before integration, without publishing or merging implicitly."
---

# Git change review

- Scope: The actual proposed diff and newly relevant history; preserve concurrent edits and the repository's existing contribution path.

1. Establish the branch, base revision, dirty files and the changes under review. Distinguish the author's work from unrelated modifications before staging, reverting or resolving a conflict.
2. Review behavior and interfaces using affected callers and tests. Check whether generated files, receipts or documentation describe the same artifact revision; a green check on an earlier commit does not qualify a changed head.
3. Inspect outgoing content and newly reachable history for inappropriate private data and third-party material when publication is requested. Pattern scans have finite coverage and do not replace a scoped content review.
4. Record actionable findings with exact locations and consequences. Resolve conflicts by preserving intended behavior, not by accepting an entire side indiscriminately.

Return the reviewed scope, findings and verification status. Review does not authorize a push, protected-branch change, merge or history rewrite; take those actions only within the owner's actual instructions.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
