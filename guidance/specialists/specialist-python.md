---
name: specialist-python
description: "Implement and review Python behavior, data boundaries, resource lifetimes and packaging within an existing project."
---

# Python implementation

- Scope: Python modules and their actual callers; preserve the project's supported interpreter and public contracts.

1. Trace the input, ownership and failure path before changing code. Identify whether the problem is behavior, type assumptions, import state, resource lifetime or packaging. Prefer an existing standard-library mechanism when it meets the requirement.
2. Keep mutable state ownership explicit. Close files, iterators and connections at their owning boundary; distinguish cancellation from ordinary failure. Validate externally supplied values before invoking callbacks or allocating large collections.
3. Test the smallest observable behavior and its important counterexample. Include empty input, malformed values, repeated invocation and failure cleanup where relevant. Check optimized execution if correctness might depend on assertions.
4. Exercise the real supported entry point when available. Separate source tests from installed-package behavior; import success alone does not qualify an installation.

Return the change, observed checks and remaining interpreter or integration uncertainty. Stop and diagnose when a fix changes unrelated behavior or requires an unavailable dependency.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
