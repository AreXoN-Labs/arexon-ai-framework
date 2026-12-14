---
name: specialist-nextjs-route-boundaries
description: "Align Next.js route data and navigation lifecycles. Use when Next.js route segments change rendering, loading or navigation behavior."
license: MIT
---

# Align Next.js route data and navigation lifecycles

## Activation

Use when Next.js route segments change rendering, loading or navigation behavior. Do not use for migrating routing systems without a requested application requirement.

## Procedure

1. Identify the router mode and installed framework conventions before editing route files. Map page, layout, loading and error ownership for the affected segment rather than assuming every file reruns together.

2. Trace route parameters, search parameters and data freshness into rendering. Use the project existing caching and revalidation policy instead of inferring freshness from an asynchronous function alone.

3. Keep server-only work and client interactions at their declared boundaries. Check whether navigation preserves a layout state that a full reload resets, especially for forms and selected project context.

4. Exercise direct load, internal navigation and back/forward traversal with representative parameters. Include loading and error states so a successful static render cannot hide a broken transition.

## Variant and failure path

A route can appear correct on hard reload while serving stale state during soft navigation. Test both entry paths and identify the owning cache or preserved layout before adding a broad forced refresh.

## Acceptance

- Direct and client-side navigation show the same intended route identity and data policy.
- Loading, error and parameter-change cases preserve state only where the route contract requires it.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
