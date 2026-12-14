---
name: specialist-rust
description: "Implement and review Rust changes with ownership, error semantics and bounded asynchronous work."
---

# Rust implementation

- Scope: Rust ownership and behavior in the affected crate; do not broaden an unsafe or asynchronous boundary incidentally.

1. Establish the data invariants and who owns each resource. Choose borrowed versus owned values from actual lifetimes; avoid cloning whole structures merely to silence a design problem.
2. Make recoverable failures explicit in the existing result types. Keep panics for violated internal assumptions where project policy permits them, and preserve useful error categories across adapters.
3. For asynchronous work, identify cancellation points, bounded queues and what happens when a future is dropped. A task spawn is not evidence that work completed; externally visible effects need their own acknowledgement.
4. Test success, invalid input and cleanup around the changed invariant. For unsafe code, explain the exact safety argument and test the boundary independently where tools are available. Compilation and linting do not establish soundness or protocol correctness.

Return the observable change, toolchain and checks, with unexecuted platform or asynchronous paths marked unknown. Investigate borrow-workaround complexity or unexplained nondeterminism before adding another abstraction.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
