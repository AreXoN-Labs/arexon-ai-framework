---
name: specialist-dotnet
description: "Implement and review .NET application behavior, asynchronous cancellation and deployment compatibility."
---

# .NET implementation

- Scope: C# or other .NET code in the affected application, its target frameworks and existing dependency-injection lifecycle.

1. Locate the real request and disposal boundary. Preserve target-framework compatibility and established exception mapping; distinguish validation failures from transport and storage failures.
2. Propagate cancellation intentionally through asynchronous calls. Avoid blocking on tasks in asynchronous request paths, and identify which operations may continue after cancellation. Dispose streams and scoped services through their owning lifetime.
3. Check nullable values, culture-sensitive parsing and numeric boundaries where input crosses the application boundary. Avoid silently normalizing identifiers or timestamps when that changes their meaning.
4. Test the changed public behavior, including cancellation, repeated calls and partial failure. Use the project's existing test and build configuration; installed application behavior, trimming and platform-specific APIs require separate evidence when relevant.

Return the implementation, compatibility constraints and observed test results. A successful build does not prove deployment readiness. Investigate hidden synchronous waits or lifetime mismatches before adding retries.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
