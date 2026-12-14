---
name: specialist-template-rendering
description: "Render server templates with explicit context contracts. Use when server-side templates change context variables, escaping or reusable fragments."
license: MIT
---

# Render server templates with explicit context contracts

## Activation

Use when server-side templates change context variables, escaping or reusable fragments. Do not use for building a client-side component system without server-rendered templates.

## Procedure

1. Identify the template engine and its actual escaping and undefined-variable policy. List the values a template requires separately from optional presentation values with deliberate defaults.

2. Keep formatting and presentation branching in the established layer. Avoid triggering hidden database or network work while rendering a property or helper that appears to return a simple value.

3. Preserve fragment inputs and output context when extracting reusable partials. Do not mark a whole string safe merely to fix one nested formatting issue; use the engine supported composition mechanisms.

4. Render representative empty, populated and malformed-context cases through the real engine. Check final output escaping and missing-value behavior rather than only asserting the template source contains a variable.

## Variant and failure path

HTML, attributes and embedded JSON are different output contexts. Use the framework specific encoding helper for each supported context and verify the resulting consumer can parse the produced data.

## Acceptance

- Required missing values fail or render according to an explicit context contract.
- Rendered fragments retain expected escaping, output structure and bounded presentation-only behavior.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
