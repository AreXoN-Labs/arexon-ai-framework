---
name: rule-timezone-explicitness
description: "Keep instants, local calendar values and durations semantically separate."
license: MIT
---

# Keep instants, local calendar values and durations semantically separate.

## Activation

Apply when code parses, compares or schedules time values across contexts. Do not apply to forcing a date-only business value into an arbitrary UTC midnight. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify whether each value denotes a unique instant, a local calendar value or elapsed duration. Use the project's existing representation and avoid relying on the host's current timezone to choose missing meaning.

2. Define acceptable offsets, precision and interval endpoints at the relevant boundary. Preserve a named zone when future local recurrence depends on its rules rather than only storing today's numeric offset.

3. Exercise ambiguous or nonexistent local times, adjacent intervals and daylight-saving transitions where applicable. Adding a fixed number of seconds is not always equivalent to moving one local calendar day.

4. Report unsupported zone data or parser behavior explicitly and preserve original input where exact reproduction matters. Do not silently normalize an ambiguous local observation into a falsely precise instant.

## Acceptance

- Time comparisons and schedules follow the stated temporal meaning.
- Ambiguity and host-timezone dependence are exposed by boundary tests.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
