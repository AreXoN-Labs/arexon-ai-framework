---
name: rule-generated-file-preservation
description: "Preserve user edits when updating generated artifacts."
license: MIT
---

# Preserve user edits when updating generated artifacts.

## Activation

Apply when a tool regenerates files that may contain user-owned changes. Do not apply to overwriting arbitrary existing paths because their names resemble generated output. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify which bytes the generator owns and the baseline it previously produced. Keep ownership separate from the current filename and retain the user's chosen destination scope.

2. Before replacement, compare the actual prior content with the expected baseline through the existing admitted filesystem mechanism. A mismatch needs an explicit merge or conflict result rather than silent overwrite.

3. Prepare candidates separately and publish references only after their required bodies are available. Preserve partial-publication evidence and avoid claiming multi-file atomicity when the backend cannot guarantee it.

4. Exercise unchanged regeneration, a user-modified file and interruption between outputs. Verify both the intended new content and the preservation of unrelated files before declaring the update complete.

## Acceptance

- Unchanged generated content updates predictably without taking over user edits.
- Conflicts and partial publication remain observable and recoverable.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
