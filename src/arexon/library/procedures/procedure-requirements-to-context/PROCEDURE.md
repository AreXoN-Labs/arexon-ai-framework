---
name: procedure-requirements-to-context
description: "Turn a task into a minimal verified instruction packet. Use when a task needs selective skills, agent guidance and dependency-complete context."
license: MIT
---

# Turn a task into a minimal verified instruction packet

## Activation

Use when a task needs selective skills, agent guidance and dependency-complete context. Do not load the full library merely because task intent is initially uncertain. Blueprint only; current authority still applies.

## Procedure

1. Identify the task outcome, required stack and independent subtasks. Read the lightweight catalog metadata and current mandatory project instructions before choosing candidates.

2. Use the task-serving model to choose candidate IDs with a reason and confidence. Select an agent only where a specialized contribution has concrete expected value.

3. Validate catalog and task digests, mandatory entries and transitive dependencies through the existing deterministic selection boundary. Reject drift rather than trusting an old decision blindly.

4. Prepare exact original instruction frames and read every selected frame. Check byte integrity and read completeness separately from permission and actual client delivery.

5. Expand only when a new requirement or uncertainty justifies it. Record the new context identity and measured preparation cost without estimating real token usage.

## Acceptance

- Selected context retains all mandatory instructions and required dependency closure.
- Task/catalog drift, read completeness and unavailable client-use evidence remain separately observable.

Keep phase inputs, artifact IDs and observed outcomes in the existing task record. Block only dependent work.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. No upstream text copied. Content status: CONTENT_CANDIDATE; execution and qualification remain separate.
