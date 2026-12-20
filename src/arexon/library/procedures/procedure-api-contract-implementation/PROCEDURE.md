---
name: procedure-api-contract-implementation
description: "Implement one approved API operation through its observable adapter."
license: MIT
---

# Implement one approved API operation through its observable adapter.

## Activation

Use when an agreed operation needs working request and response behavior. Exclude changing unrelated endpoints or choosing a new transport framework. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Turn the accepted operation into concrete valid and invalid request examples. Define response variants, effect identity and the validation point before selecting handler structure.

2. Trace the existing adapter into the domain service and persistence boundary. Implement the smallest seam that satisfies the examples while preserving current authentication and authorization checks.

3. Test malformed input, a domain rejection and failure after an effect starts through the actual supported adapter. A helper returning the right object does not establish wire serialization or status behavior.

4. Reconcile observed responses and stored effects with the contract. Deliver the implementation and caller examples with unavailable network or deployment scope explicit, rather than advertising an untested endpoint as generally available.

## Acceptance

- The adapter returns the agreed status, headers and body for covered cases.
- Invalid input fails before effects and uncertain partial completion stays visible.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
