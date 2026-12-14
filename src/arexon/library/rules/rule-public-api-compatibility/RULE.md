---
name: rule-public-api-compatibility
description: "Evaluate compatibility through actual downstream-shaped callers."
license: MIT
---

# Evaluate compatibility through actual downstream-shaped callers.

## Activation

Apply when a public interface or serialized contract changes. Do not apply to treating every internal refactor as a public compatibility event. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Name the compatibility dimension relevant to the task: source calls, binary loading, wire data or observable behavior. Keep the supported consumer population explicit before choosing a migration.

2. Compare preconditions, ownership, defaults and errors as well as method names. A function that still compiles can break callers by returning mutable shared data or strengthening an input condition.

3. Exercise representative existing consumers and a boundary case affected by the new contract. Avoid adding broad shims that hide unsupported behavior behind an apparently compatible signature.

4. Document a concrete migration only when compatibility intentionally changes. Keep unexecuted platform or downstream versions unqualified rather than claiming universal compatibility from one successful local caller fixture.

## Acceptance

- Supported callers retain the promised behavior or receive a specific migration.
- Unverified compatibility dimensions remain clearly scoped.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
