---
name: specialist-elixir-process-supervision
description: "Choose Elixir process failure and restart semantics. Use when Elixir applications use GenServers, supervision trees or linked workers."
license: MIT
---

# Choose Elixir process failure and restart semantics

## Activation

Use when Elixir applications use GenServers, supervision trees or linked workers. Do not use for creating a process for purely local computation without state or lifecycle ownership.

## Procedure

1. Identify each process responsibility, state owner and restart requirement. Distinguish a recoverable worker failure from invalid persistent input that would produce an endless restart loop.

2. Choose supervision strategy according to which siblings depend on one another. Keep initialization deterministic and report startup failure when prerequisites are missing rather than launching a partially usable process.

3. Define synchronous call timeouts, asynchronous message ordering and caller failure behavior. A timed-out call may still be processed; keep effect identity explicit when repetition would matter.

4. Exercise worker crashes, supervisor restart limits and shutdown while messages remain pending. Observe state reconstruction and caller results rather than treating a new process identifier as full recovery.

## Variant and failure path

Links and monitors serve different lifecycle relationships. Use monitoring when an observer should learn about termination without sharing the failure boundary, and test the resulting DOWN handling explicitly.

## Acceptance

- Restart and shutdown tests match the declared dependency and state-reconstruction model.
- Timeouts and repeated messages cannot be misreported as proof that prior work had no effect.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
