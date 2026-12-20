---
name: template-document-example-check
description: "Record an executable documentation example and its observed limits."
license: MIT
---

# Record an executable documentation example and its observed limits.

## Activation

Use when a changed user example needs interface-accurate verification. Exclude loading writing guidance for an unrelated code-only task. Instantiate only needed fields in the existing task record. Reading this schema creates no files, services or authority.

## Procedure

- example: {source_document, reader_task, supported_version, command_or_request, placeholders}.
- expected: {stdout_or_response, exit_or_status, effects, prerequisites}.
- observed: {actual_result, environment, negative_case, candidate_digest, unsupported_scope}.

1. Resolve flags, argument types and prerequisites against the supported implementation before executing the example. Keep shell expansion distinct from a process argument array and use owned fixtures for effects.

2. Compare actual output and state with the promised result when the environment permits execution. If only syntax or source review was possible, state that qualification precisely and preserve the reader's remaining step. Preserve UNKNOWN for unobserved values and give a reason for N/A; a completed form is not execution evidence.

## Acceptance

- The example uses real supported inputs and truthful expected outcomes.
- Source inspection and actual execution are explicitly differentiated.

## Provenance

Original MIT template, copyright AreXoN Labs. No upstream or private text copied. Content status: CONTENT_CANDIDATE. Practical usefulness and runtime outcomes require separate observed task evidence.
