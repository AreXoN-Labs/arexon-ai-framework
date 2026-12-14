---
name: rule-avoid-eager-materialization
description: "Retain only the data the operation actually needs."
license: MIT
---

# Retain only the data the operation actually needs.

## Activation

Apply when a stream or query is fully materialized for a small summary. Exclude forcing streaming where random access is a real requirement.

## Execution

Identify the required result and whether iteration must be repeated. Use bounded accumulators or an explicit limited buffer where appropriate. Do not hide an unbounded list inside an abstraction and then report the outer API as streaming. Preserve complete input and failure accounting.

## Verification

Use an input larger than the retained sample and observe peak retained items plus correct final counts, including interrupted input.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
