---
name: rule-error-cause-preservation
description: "Preserve actionable error causes across subsystem boundaries."
license: MIT
---

# Preserve actionable error causes across subsystem boundaries.

## Activation

Apply when failure data crosses an adapter or abstraction boundary. Do not apply to wrapping every exception without a caller recovery requirement. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify which failure distinctions the caller needs to retry, correct input or stop. Keep those stable categories separate from diagnostic prose and implementation-specific stack information.

2. Attach useful operation context without discarding the underlying cause where the language and public interface support it. Avoid replacing a known conflict with an undifferentiated temporary failure.

3. Preserve whether partial effects occurred or remain unknown. Raising an exception after a write does not prove that the write was undone, even if a cleanup handler completed.

4. Exercise the original failure through the outer API and inspect both recovery data and safe diagnostics. Keep cancellation and platform denial distinct from ordinary errors rather than converting either into a successful empty result.

## Acceptance

- Callers can choose the documented recovery action without parsing prose.
- Cause and partial-effect information survive the relevant boundary.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
