---
name: specialist-css-design-tokens
description: "Evolve design tokens without breaking consumers. Use when a web interface changes shared color, spacing, typography or semantic tokens."
license: MIT
---

# Evolve design tokens without breaking consumers

## Activation

Use when a web interface changes shared color, spacing, typography or semantic tokens. Do not use for rebranding the product or replacing its visual system without authorization.

## Procedure

1. Identify primitive tokens, semantic roles and component-specific aliases in the existing system. Preserve the distinction between a raw value and a role such as warning text or interactive focus.

2. Trace affected consumers before renaming or removing a token. Keep fallback behavior explicit and avoid a global substitution that changes unrelated components sharing a numeric or color value.

3. Check theme overrides and inheritance boundaries. Prefer a semantic alias when the same component role needs different values across supported themes rather than duplicating the component stylesheet.

4. Exercise representative components under each affected theme and interaction state. Check contrast and focus visibility using the project existing tooling rather than declaring success from a palette sample alone.

## Variant and failure path

A CSS custom property can be syntactically valid but produce an invalid computed declaration at its use site. Test the resulting property behavior and preserve an appropriate fallback where the token contract allows it.

## Acceptance

- Token consumers retain intentional semantic roles across affected themes.
- Migration checks expose removed names, invalid computed values and changed interaction-state readability.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
