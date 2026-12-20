---
name: rule-parser-resource-limits
description: "Bound parser work independently from apparent input size."
license: MIT
---

# Bound parser work independently from apparent input size.

## Activation

Apply when a parser accepts nested, compressed or adversarially shaped input. Do not apply to imposing arbitrary limits on unrelated trusted in-memory values. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify resource dimensions that can expand independently: nesting, token count, decoded bytes, references and retained objects. Compressed or compact text length alone may not bound work or memory.

2. Use the existing parser's supported limits and safe resolution behavior. Do not fetch external entities or execute fallback interpreters to make a rejected document appear valid.

3. Define a clear failure for exceeded limits and preserve the original input. Partial parsing must remain distinct from a complete empty document or a successfully validated prefix.

4. Exercise a small boundary fixture and an exceeded dimension without allocating a harmful payload. Record which limits were actually enforced and which depend on an unavailable parser or platform integration.

## Acceptance

- Exceeded resource limits fail explicitly in the tested parsing boundary.
- Partial or unsupported parsing cannot be reported as complete validation.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
