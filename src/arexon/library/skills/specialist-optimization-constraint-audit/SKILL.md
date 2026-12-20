---
name: specialist-optimization-constraint-audit
description: "Verify optimization feasibility and objective meaning."
license: MIT
---

# Verify optimization feasibility and objective meaning.

## Activation

Use when an optimization result must satisfy declared constraints. Do not use for equating a local optimum or solver status with a proven global optimum. Confirm the actual approved tools and supported formats before editing; unavailable operations remain NOT_RUN.

## Procedure

1. Write the objective, variable domains and constraints in the units actually used. Check signs and inequality directions against a small concrete feasible example before running a solver.

2. Inspect scaling and discrete versus continuous assumptions. Relaxing an integer or logical constraint changes the problem and must not be hidden as a harmless performance setting.

3. Evaluate every constraint independently on the returned candidate using meaningful tolerances. Compare the objective with a known feasible baseline rather than accepting a lower but infeasible number.

4. Record termination reason, feasibility margin and any optimality certificate the method genuinely supplies. If global guarantees or required solver features are unavailable, label that scope unproven without inventing a certificate.

## Acceptance

- Accepted candidates satisfy all original constraints and the declared objective criterion; report the feasible-baseline comparison without requiring strict improvement unless the task demands it.
- Local, relaxed and globally certified results remain distinct.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream text copied; references are empty. Content status: CONTENT_CANDIDATE. Tool availability, execution and practical effectiveness require separate evidence.
