---
name: specialist-go
description: "Implement and review Go packages with explicit cancellation, error ownership and concurrency boundaries."
---

# Go implementation

- Scope: Go package behavior, goroutine ownership and the specific interfaces affected by the task.

1. Follow the request through existing interfaces before adding abstractions. Prefer a small concrete implementation until multiple callers justify an interface; preserve established error and context conventions.
2. Give every goroutine a clear owner and termination condition. Propagate cancellation to blocking work, close channels only from the responsible producer, and avoid using timing sleeps as synchronization.
3. Distinguish an empty result from a failed operation. Wrap errors with useful operation context without exposing input secrets. State which mutations can have occurred before an error returns.
4. Test behavior with controlled inputs and synchronization. Cover cancellation, partial reads, duplicate requests and concurrent access when those paths exist. Use the project's available race checks for changed shared state rather than treating compilation as concurrency proof.

Report the exercised package and toolchain, actual results and unsupported runtime cases. A hanging test or unexplained race is a failure to investigate, not a reason to lengthen timeouts blindly.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
