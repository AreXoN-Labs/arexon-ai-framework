---
name: procedure-architecture-slice-validation
description: "Validate an architectural choice with a bounded executable slice."
license: MIT
---

# Validate an architectural choice with a bounded executable slice.

## Activation

Use when a consequential architecture assumption can be tested locally. Exclude replacing the system architecture from a diagram or benchmark alone. Use the current project tools and authorization; this procedure does not install dependencies, activate hooks or grant access.

## Procedure

1. Identify the disputed assumption and the decision it could change. Choose one representative caller path whose observable result distinguishes the viable alternatives.

2. Build the smallest assigned slice using existing components and explicit temporary ownership. Preserve the current implementation as a reference without copying the entire environment or introducing speculative infrastructure.

3. Exercise the assumption's difficult case, such as a failure boundary, dependency cycle or resource bottleneck. Compare equivalent workloads and include any glue or migration cost needed by the candidate.

4. Record what the experiment supports, what remains untested and the condition for reconsidering the choice. Keep the slice as evidence or integrate it only within current authorization; one successful path is not a full architecture qualification.

## Acceptance

- The slice actually discriminates the stated assumption under explicit conditions.
- The recommendation includes integration costs and unresolved system-level limits.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Implementation, actual execution and practical effectiveness require separate task evidence.
