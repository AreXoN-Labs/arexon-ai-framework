---
name: specialist-architecture
description: "Evaluate or design a bounded architecture change from concrete requirements, dependencies and operational evidence."
---

# Architecture decisions

- Scope: The decision requested and affected component boundaries; retain existing working mechanisms unless their limitations explain a necessary change.

1. Write down the observable requirement and constraints that drive the decision. Trace existing ownership, data flow and failure recovery before adding a service, abstraction or deployment target.
2. Compare a small set of viable options using the same criteria: correctness, coupling, operational cost, resource use and migration risk. Distinguish measured limitations from anticipated scale and personal preference.
3. Explain the chosen boundary and contracts. Include partial failures, version drift and who owns state or external effects. Identify reversible steps and the evidence required before committing to an expensive transition.
4. Check the proposal against real call sites or a focused prototype. A diagram is not implementation proof; record what was tested and what remains a design assumption.

Return the decision, alternatives, consequences and next concrete change. Do not introduce a broader platform rebuild when a local repair meets the accepted requirement.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
