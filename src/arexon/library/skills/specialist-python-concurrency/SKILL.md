---
name: specialist-python-concurrency
description: "Choose safe Python concurrency boundaries. Use when Python work crosses threads, processes or shared mutable callbacks."
license: MIT
---

# Choose safe Python concurrency boundaries

## Activation

Use when Python work crosses threads, processes or shared mutable callbacks. Do not use for selecting a concurrency model without a concrete workload or shared-state concern.

## Procedure

1. Identify whether the work waits on I/O, executes Python computation or invokes native code. Measure the existing bottleneck before selecting threads, processes or sequential execution.

2. Define ownership of inputs, results and shared state. Pass immutable snapshots or explicit synchronization rather than depending on incidental interpreter behavior for compound operations.

3. Bound submitted work and pending results. Specify how worker exceptions, cancellation and parent shutdown affect work that has started, queued work and partially collected output.

4. Exercise a deterministic interleaving around the shared-state boundary and a worker failure. Check shutdown releases workers and that retries cannot repeat externally visible effects without an explicit policy.

## Variant and failure path

Process workers introduce serialization and startup behavior absent from threads. Verify supported start methods and picklable callables in the target environment; a successful same-process test does not qualify process execution.

## Acceptance

- Result ordering and failure semantics are specified and tested under bounded workload.
- Shared-state tests expose races without sleep-based timing assumptions, and shutdown leaves no owned worker running.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
