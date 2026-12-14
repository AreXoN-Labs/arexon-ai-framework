---
name: specialist-express-middleware
description: "Make Express middleware completion unambiguous. Use when Express request pipelines change middleware ordering or asynchronous failures."
license: MIT
---

# Make Express middleware completion unambiguous

## Activation

Use when Express request pipelines change middleware ordering or asynchronous failures. Do not use for adding a middleware framework to a non-Express service.

## Procedure

1. Trace the order of application, router and error middleware. Identify which component may finish the response and which must transfer control with next before later middleware can run.

2. Keep each request path to one response completion. Await asynchronous work according to the installed Express error-propagation behavior and avoid calling next after a terminal response.

3. Check body parsing and route parameter assumptions before domain effects. Preserve error categories through the configured error handler rather than serializing arbitrary thrown values directly.

4. Exercise synchronous failure, rejected asynchronous work and a response already partly sent. Observe status, body and duplicate-send diagnostics through real request tests rather than isolated middleware calls.

## Variant and failure path

Error propagation differs across supported Express versions. Use the project established wrapper or native behavior after confirming that version; do not assume every rejected promise automatically reaches the error middleware.

## Acceptance

- Every tested request terminates once or deliberately continues to the next handler.
- Asynchronous failures reach the intended handler without hanging requests or a second response write.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
