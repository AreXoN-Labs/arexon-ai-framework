---
name: rule-cache-key-completeness
description: "Bind cached results to every input that affects their meaning."
license: MIT
---

# Bind cached results to every input that affects their meaning.

## Activation

Apply when an operation reuses cached decisions, context or derived data. Do not apply to caching sensitive or mutable state without a defined reuse contract. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. List semantic inputs including source version, task, project scope, configuration and algorithm revision where relevant. A cache key that covers only visible request text can reuse an answer under different requirements.

2. Define invalidation when any relevant input changes or is withdrawn. Keep authorization checks independent from cached data so a hit does not restore expired or revoked authority.

3. Return detached cached observations and preserve current source integrity checks where the reader contract requires them. A cached decode can be reused without skipping acquisition of bytes that must be freshly verified.

4. Exercise a true repeat and one change per important key dimension. Verify that unaffected entries remain reusable when targeted invalidation is supported rather than clearing all memory indiscriminately.

## Acceptance

- Valid repeats reuse the intended result without semantic drift.
- Changed sources or scope cannot silently reuse stale derived data.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
