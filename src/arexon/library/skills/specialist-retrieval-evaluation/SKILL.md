---
name: specialist-retrieval-evaluation
description: "Measure mandatory-evidence recall and excess context against a pinned corpus."
license: MIT
---

# Retrieval Evaluation

## Activation
- Use when a retriever selects chunks needed for a defined task.
- Do not use for grading answer prose without inspecting retrieved sources.

## Procedure
1. Freeze corpus versions, chunking, queries and relevance judgments before tuning. Identify mandatory facts or instructions and distinguish a relevant document from a chunk containing required evidence.
2. Measure task-level recall alongside irrelevant context within the delivered budget. Keep unanswerable queries, ambiguous judgments and failed retrieval; misses must not acquire invented citations.
3. Compare full, selective and cached loading on the same permitted source set. Include source changes, withdrawn access and duplicates so a warm cache cannot conceal stale content.
4. Inspect whole-task completeness rather than only similarity averages. Report context bytes and actual token counters separately, including selection overhead when observable. Smaller context is not an improvement when required evidence disappears.

## Acceptance
- Held-out queries retain mandatory evidence or report explicit unresolved misses.
- Source and access changes invalidate stale results without claiming token savings from bytes.

## Provenance
Pin model, data split, inference configuration and grading evidence. Unobserved deployment behavior remains UNKNOWN; design references identify related inventory metadata rather than copied instructions or proven effectiveness.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
