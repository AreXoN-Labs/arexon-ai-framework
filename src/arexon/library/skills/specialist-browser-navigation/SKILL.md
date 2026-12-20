---
name: specialist-browser-navigation
description: "Keep browser URL and UI state consistent. Use when web applications change history, route state or back/forward interactions."
license: MIT
---

# Keep browser URL and UI state consistent

## Activation

Use when web applications change history, route state or back/forward interactions. Do not use for introducing a router for a static page with no navigable state.

## Procedure

1. Identify which state belongs in the URL, history entry or transient component memory. Preserve deep-link behavior for state that users expect to share or recover after a reload.

2. Choose push versus replace according to whether the action creates a meaningful navigation step. Avoid producing one history entry per intermediate keystroke unless that is the declared interaction.

3. Handle popstate and router lifecycle updates through the existing owner. Restore scroll and focus according to the application navigation contract rather than assuming browser and router behavior are identical.

4. Exercise direct loading, internal links, repeated filter edits and back/forward traversal. Compare URL, visible content and selected context after each step rather than checking route strings alone.

## Variant and failure path

A cached view can survive history traversal with stale in-memory filters. Reconcile from the authoritative history or URL state and test the case where another route changed the shared component while it was inactive.

## Acceptance

- Reloaded and history-restored routes show the intended state without duplicate history noise.
- Back/forward checks preserve focus, scroll and context according to the supported application behavior.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
