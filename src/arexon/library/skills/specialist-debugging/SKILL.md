---
name: specialist-debugging
description: "Diagnose a reproducible defect, distinguish causes from symptoms and verify a focused repair."
---

# Defect diagnosis

- Scope: The reported failure and affected behavior; preserve unrelated working changes and valid prior evidence.

1. Reproduce the smallest observable failure with the available input and environment. Record what was expected, what happened and which layer produced the first relevant error.
2. Form a specific explanation that predicts a new observation. Inspect the nearest data or control boundary needed to test it; avoid broad environment changes or repeated attempts that cannot distinguish hypotheses.
3. Add a regression case for the actual defect. Fix the cause at its owning boundary, including the corresponding invalid or partial input path. Do not convert an exception into apparent success merely to remove the symptom.
4. Re-run the failing case and directly affected behavior. Broaden regression only when changed dependencies or observed failures justify it. If reproduction is unavailable, state that limit and separate source reasoning from execution proof.

Return the cause, fix and evidence. Repeated failure without a new observation is a trigger to reconsider the hypothesis, not rename the same workaround.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
