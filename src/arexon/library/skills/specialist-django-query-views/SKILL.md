---
name: specialist-django-query-views
description: "Keep Django views within a deliberate query budget. Use when Django views or serializers traverse querysets and related objects."
license: MIT
---

# Keep Django views within a deliberate query budget

## Activation

Use when Django views or serializers traverse querysets and related objects. Do not use for general database administration or changing indexes without an observed application query issue.

## Procedure

1. Identify when the queryset is evaluated and which template or serializer accesses related fields. Record the representative request shape before optimizing query count or object loading.

2. Use select_related for appropriate single-valued relations and prefetch_related for multi-valued relations according to actual access. Avoid loading entire related tables to fix one missing eager-load path.

3. Preserve ordering, pagination and result semantics when changing queryset composition. Check annotations and distinct behavior so duplicate joins do not silently alter returned objects or aggregate values.

4. Exercise empty, typical and multi-related-object requests using the project query-count tools when available. Compare response content as well as query count to prevent an apparently faster incomplete response.

## Variant and failure path

Deferred fields can trigger extra queries later during serialization. Inspect the final response path, not only queryset construction, and include enough related records to expose a linear query-growth pattern.

## Acceptance

- Representative view results remain identical under a documented bounded query expectation.
- Pagination and related-object tests expose both missing data and per-record query growth.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
