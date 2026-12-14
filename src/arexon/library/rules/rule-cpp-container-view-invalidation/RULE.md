---
name: rule-cpp-container-view-invalidation
description: "Revalidate C++ views after mutations that can invalidate storage."
license: MIT
---

# Revalidate C++ views after mutations that can invalidate storage.

## Activation

Apply when references, spans or iterators survive a container mutation. Exclude assuming every container operation invalidates every view identically.

## Execution

Use the specific container and operation invalidation contract. Keep retained views within a stable lifetime or rebuild them after mutation; reserve alone does not establish safety for all future operations. Do not return a view into a temporary created during adaptation.

## Verification

Exercise the relevant reallocation, erase or replacement path and inspect stored consumers through the available lifetime-checking setup.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
