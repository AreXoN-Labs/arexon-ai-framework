---
name: procedure-critical-hook-gating
description: "Run opt-in critical guards before a registered protected action."
license: MIT
---

# Run opt-in critical guards before a registered protected action.

## Activation

Use explicitly when a trusted host requires a task-specific before-action check. Do not use for installing global hooks or executing callback names imported from JSON. This is an opt-in host workflow, not a background service or permission grant. Confirm the named API exists in the actual installed candidate.

## Procedure

1. Use EventHooks in src/arexon/workflows/automation.py with the caller's project and scope. Register actual trusted code callbacks, mark the relevant guard critical and enable it explicitly for the requested host workflow.

2. Execute a protected action using one stable operation ID and exact payload. A failed critical before-action guard must prevent the action; optional guard diagnostics should remain visible without silently changing that contract.

3. If a guard returns PENDING, obtain its actual result and resolve it through the live operation before continuing. Pending is not PASS, and cooperative time limits are not forced process termination.

4. Inspect the operation report and effect count using an owned fixture when testing. Preserve terminal results after cancellation or exceptional interruption so another call with the same operation ID cannot repeat the effect.

## Acceptance

- Critical failure prevents the protected callback and pending remains explicit.
- Repeated observation cannot redispatch an already started terminal action.

## Provenance

Original MIT guidance, copyright AreXoN Labs. Source paths identify existing project mechanisms, not execution evidence. Content status: CONTENT_CANDIDATE. Unavailable integrations remain NOT_RUN; no upstream or private text copied.
