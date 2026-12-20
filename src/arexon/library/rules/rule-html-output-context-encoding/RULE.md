---
name: rule-html-output-context-encoding
description: "Encode output for its actual HTML or script context."
license: MIT
---

# Encode output for its actual HTML or script context.

## Activation

Apply when external text enters rendered HTML, attributes or embedded data. Exclude marking an entire string safe to bypass a display issue.

## Execution

Use the framework escaping or serialization facility for the specific destination. HTML text, attribute content and embedded JavaScript/JSON do not share one universal escaping rule. Keep trusted markup construction separate from untrusted values and avoid introducing executable content to fix formatting.

## Verification

Render inert special-character fixtures and verify the consumer receives intended text without executing an inserted element or script.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
