---
name: specialist-java
description: "Implement and review Java services and libraries with explicit state, exceptions and concurrency contracts."
---

# Java implementation

- Scope: Java code and its real service or library boundary, using the project's established build and runtime.

1. Trace validation, transaction ownership and exception mapping through the actual caller. Separate domain rejection from infrastructure failure; preserve compatibility for serialized data and public methods.
2. Keep mutable objects from crossing ownership boundaries accidentally. Close resources at their owner, and make executor lifecycle and cancellation explicit. A cancelled future does not prove a remote operation was undone.
3. Inspect collection size, nullability and numeric conversion assumptions. Prefer a bounded operation or batch when the input can grow; avoid introducing framework annotations whose lifecycle effects are unclear.
4. Test externally observable behavior with controlled collaborators. Include malformed input, duplicate requests, transaction rollback and concurrent access only where affected. Run the existing relevant build tasks without treating a successful compile as service integration evidence.

Report changed behavior, tests and runtime assumptions. Escalate an unresolved transaction or compatibility ambiguity before replacing a failure with a default value that could conceal data loss.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
