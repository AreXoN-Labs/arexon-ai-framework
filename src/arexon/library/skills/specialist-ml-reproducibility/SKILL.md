---
name: specialist-ml-reproducibility
description: "Reproduce an ML result with pinned inputs and justified nondeterminism bounds."
license: MIT
---

# Ml Reproducibility

## Activation
- Use when a reported training or inference result needs independent reproduction.
- Do not use for assuming a random seed guarantees identical results everywhere.

## Procedure
1. Freeze task, dataset split, preprocessing, code and relevant runtime configuration. Record measurement boundaries and missing artifacts before chasing the headline score.
2. Repeat the smallest meaningful run under supported conditions. Control declared randomness, while distinguishing random sampling, parallel ordering and nondeterministic kernels from an actual regression.
3. Compare artifacts and task metrics under a justified equality or tolerance rule. Retain failed runs and variation rather than selecting the closest successful repetition or tuning on the reproduction set.
4. Investigate discrepancies by changing one material condition at a time. Preserve exact run identities and resource observations. If an absent dataset, proprietary endpoint or incompatible runtime prevents reproduction, report the verified subset and prerequisite rather than substituting an unrelated model and calling it reproduced.

## Acceptance
- The recipe pins data, code/configuration and a justified comparison tolerance.
- Repeated outcomes retain failures and unresolved environment differences.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
