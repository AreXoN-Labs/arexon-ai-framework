---
name: rule-boundary-type-validation
description: "Validate externally supplied types before domain effects."
license: MIT
---

# Validate externally supplied types before domain effects.

## Activation

Apply when external values cross a typed application boundary. Do not apply to adding redundant validation to every trusted local assignment. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the first point where data leaves its trusted representation and enters domain behavior. Keep the validation at that observable boundary rather than scattering inconsistent checks across callers.

2. Specify exact accepted types and meaningful alternatives. Treat false, zero, null and omitted input separately when the contract gives them different meanings; annotations alone do not inspect runtime values.

3. Reject malformed values before callbacks, writes or large allocations that depend on them. Coercion is acceptable only when the public contract explicitly defines what the coercion means.

4. Exercise one valid value and the most plausible wrong-type counterexample through the real boundary. Keep failure diagnostics useful without echoing sensitive payloads or changing the project's established error conventions.

## Acceptance

- Wrong-type input cannot reach the protected domain effect.
- Validation follows the actual public contract rather than annotation appearance.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
