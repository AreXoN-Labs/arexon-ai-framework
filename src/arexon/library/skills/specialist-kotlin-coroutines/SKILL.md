---
name: specialist-kotlin-coroutines
description: "Preserve Kotlin structured concurrency. Use when Kotlin suspend functions, coroutine scopes or Flow pipelines change."
license: MIT
---

# Preserve Kotlin structured concurrency

## Activation

Use when Kotlin suspend functions, coroutine scopes or Flow pipelines change. Do not use for using coroutines to hide blocking work without an owning lifecycle.

## Procedure

1. Identify the scope and Job that own each coroutine. Use a request or lifecycle owner rather than creating untracked global work whose failure and completion are invisible.

2. Propagate cancellation and inspect broad catch blocks for swallowed CancellationException. Place suspending cleanup carefully and keep non-cancellable sections limited to necessary bounded finalization.

3. Choose Flow operators according to ordering and cancellation needs. Distinguish mapLatest cancellation from ordered map behavior, and avoid collecting the same cold flow unintentionally multiple times.

4. Exercise a failing child, cancelled collector and slow downstream consumer with the existing coroutine-test tools. Check cleanup and observed results rather than advancing virtual time until a test happens to pass.

## Variant and failure path

Switching dispatchers does not make an arbitrary blocking API cancellable. Identify whether interruption or another explicit cancellation mechanism exists, and document a bounded shutdown limit when it does not.

## Acceptance

- Coroutine lifetime follows its declared owner and cancellation is not converted into success.
- Flow tests demonstrate intended ordering, collector count and cleanup under slow or cancelled consumption.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
