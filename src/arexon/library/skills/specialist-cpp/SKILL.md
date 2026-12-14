---
name: specialist-cpp
description: "Implement and review C++ resource ownership, bounds and compatibility without introducing unnecessary machinery."
---

# C++ implementation

- Scope: C++ interfaces, object lifetimes and binary compatibility directly touched by the request.

1. Identify the supported language standard, build configuration and calling boundary. Preserve ownership and exception conventions; do not silently change an exported layout or allocation contract.
2. Prefer scoped ownership for acquired resources. Check arithmetic before allocation or indexing, and distinguish byte counts from element counts. Treat non-owning views as lifetime-bound, especially across asynchronous callbacks.
3. Define failure behavior before mutating shared or persistent state. Ensure destruction and error cleanup preserve the required invariant; do not assume that catching an exception reverses an earlier effect.
4. Add focused behavioral and boundary tests. Exercise zero length, maximum supported size, aliasing and move paths where relevant. Use already available sanitizer or debug builds for affected memory risks and report their exact scope.

Deliver the change, compatibility implications and observed checks. Unsupported compiler configurations remain unverified. A sanitizer finding or lifetime ambiguity requires resolution rather than suppressing the diagnostic.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
