---
name: specialist-test-design
description: "Design discriminating acceptance, regression and failure tests for a concrete observable behavior."
---

# Behavioral test design

- Scope: The behavior and risk being changed; avoid tests that merely repeat implementation details or assert documentation wording.

1. State an independent expected outcome from the requirement. Identify what a plausible incorrect implementation would do, then choose inputs that distinguish it from the correct behavior.
2. Cover the important boundary: malformed or missing input, changed versions, cancellation, ownership, repeated effects or resource exhaustion as applicable. Keep synthetic fixtures realistic enough to exercise the actual decision, without importing unrelated infrastructure.
3. Choose the narrowest public seam that demonstrates the behavior. Use a test double for unavailable external work, but label it clearly; a fixture response cannot qualify a real integration or provider.
4. Preserve meaningful failure output and denominators. Required skipped or unexecuted tests stay unresolved. Avoid inventing zeros for unavailable measurements or weakening assertions after a failure.

Return cases, observed results and the exact qualified scope. If an acceptance criterion cannot be observed, expose the missing prerequisite rather than replacing it with a conveniently passing proxy.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
