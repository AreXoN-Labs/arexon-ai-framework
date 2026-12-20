---
name: agent-async-runtime-tracer
description: "Trace asynchronous task lifetime and cancellation in a bounded Python failure."
license: MIT
---

# Async Runtime Tracer

## Activation

Use when concurrent Python work hangs, leaks tasks, or loses cancellation. Exclude general Python edits without an asynchronous failure. Delegate when an isolated lifetime investigation can proceed while another worker preserves the application feature.

## Procedure

Receive a minimal reproduction, task creation sites, interpreter version, and observed completion behavior. Own the task-lifetime trace and a narrowly assigned async boundary; preserve other contributors' changes.

1. Map task ownership, awaiting, cancellation propagation, and cleanup paths. Distinguish an unawaited task from a blocked event loop or a deliberately long-running operation.

2. Exercise cancellation before start, during awaited work, and during finalization using bounded fixtures. Preserve the original failure evidence and avoid changing timeout values merely to hide it.

3. Return the lifetime diagram, evidenced failure mechanism, assigned-file change if authorized, and focused regression results. Identify external service behavior that the fixture could not observe.

This inert role does not launch agents or expand permissions. Report observed usage if available; otherwise mark it unknown without blocking unrelated work.

## Acceptance

- The trace names the owner and termination path of every relevant task.

- The proposed repair survives cancellation and preserves failure visibility without orphaned work.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
