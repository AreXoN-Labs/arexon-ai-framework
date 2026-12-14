# Functional comparison — Codex, ECC and AreXoN

Status: PARTIAL evidence-scoped implementation comparison. This is not the 27-trial performance benchmark.

Functional snapshot through INTENSIVE-03; subsequent combined blocks and specialist library are excluded from these scores.

A = native Codex; B = the same Codex + ECC; C = the same Codex + AreXoN. Future C is conditional on completion of all 87 original capabilities. Each row has one shared scope and equal weight. Inheritance uses MAX, never addition.

ECC snapshot: **v2.2.3**, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`. Native evidence uses current official documentation captured on 14 December 2026; it does not certify local CLI v0.177.4, account entitlements or every client surface.

Scores are ordinal completeness judgments. UNKNOWN stays null; it contributes only uncertainty bounds, never a zero point. Scored-only means have different denominators and cannot establish a ranking. Specialist content breadth is a separate dimension from runtime mechanisms.

| Configuration | Bounds | Scored-only mean | Scored/all | UNKNOWN |
| --- | ---: | ---: | ---: | ---: |
| A | 48.32–99.04 | 70.77 | 71/104 | 33 |
| B | 62.98–100.00 | 73.88 | 89/104 | 15 |
| C | 55.53–100.00 | 70.43 | 82/104 | 22 |
| Future C | 86.54–100.00 | 100.00 | 90/104 | 14 |

Separate cohorts prevent instruction-topic breadth from hiding the core-mechanism denominator.

| Cohort | A | B | C | Future C |
| --- | ---: | ---: | ---: | ---: |
| 87 original mechanisms | 54.31–98.85; 69.49 (68/87) | 55.75–100.00; 67.71 (72/87) | 62.93–100.00; 69.30 (79/87) | 100.00–100.00; 100.00 (87/87) |
| 17 extra content/interaction scopes | 17.65–100.00; 100.00 (3/17) | 100.00–100.00; 100.00 (17/17) | 17.65–100.00; 100.00 (3/17) | 17.65–100.00; 100.00 (3/17) |

Category cells show bounds; scored-only mean (scored/all).

| Category | A | B | C | Future C |
| --- | ---: | ---: | ---: | ---: |
| Context and memory | 39.58–100.00; 59.38 (8/12) | 39.58–100.00; 59.38 (8/12) | 52.08–100.00; 62.50 (10/12) | 100.00–100.00; 100.00 (12/12) |
| Distribution and interoperability | 52.78–100.00; 67.86 (7/9) | 52.78–100.00; 67.86 (7/9) | 52.78–100.00; 67.86 (7/9) | 100.00–100.00; 100.00 (9/9) |
| Instructions and packages | 58.33–100.00; 75.00 (7/9) | 61.11–100.00; 68.75 (8/9) | 80.56–100.00; 80.56 (9/9) | 100.00–100.00; 100.00 (9/9) |
| Interfaces | 90.00–100.00; 90.00 (5/5) | 90.00–100.00; 90.00 (5/5) | 90.00–100.00; 90.00 (5/5) | 100.00–100.00; 100.00 (5/5) |
| Models and tools | 67.86–85.71; 67.86 (7/7) | 67.86–100.00; 79.17 (6/7) | 67.86–100.00; 79.17 (6/7) | 100.00–100.00; 100.00 (7/7) |
| Native interaction extras | 100.00–100.00; 100.00 (3/3) | 100.00–100.00; 100.00 (3/3) | 100.00–100.00; 100.00 (3/3) | 100.00–100.00; 100.00 (3/3) |
| Performance and evaluation | 31.82–100.00; 70.00 (5/11) | 34.09–100.00; 62.50 (6/11) | 45.45–100.00; 55.56 (9/11) | 100.00–100.00; 100.00 (11/11) |
| Project automation | 61.36–100.00; 75.00 (9/11) | 63.64–100.00; 70.00 (10/11) | 65.91–100.00; 72.50 (10/11) | 100.00–100.00; 100.00 (11/11) |
| Project state | 47.73–100.00; 65.62 (8/11) | 52.27–100.00; 60.00 (10/11) | 61.36–100.00; 61.36 (11/11) | 100.00–100.00; 100.00 (11/11) |
| Security and rights | 64.58–100.00; 64.58 (12/12) | 64.58–100.00; 64.58 (12/12) | 68.75–100.00; 68.75 (12/12) | 100.00–100.00; 100.00 (12/12) |
| Specialist instruction content | 0.00–100.00; UNKNOWN (0/14) | 100.00–100.00; 100.00 (14/14) | 0.00–100.00; UNKNOWN (0/14) | 0.00–100.00; UNKNOWN (0/14) |

**Separate progress axes:** 41 canonical UCF implementation subsets versus 58 positive original common-scope ratings. Neither means a fully accepted UCF. CLI/C09/security/documentation primitives may contribute before full capability acceptance.

**Actual installed evidence:** [INTENSIVE-02](intensive-02.md) has 55 application files and 307 normal/optimized source tests; [INTENSIVE-03](intensive-03.md) has 57 application files and 333 normal/optimized source tests. Both passed their recorded installed BP01–BP05 checks plus 3/4 new API/CLI checks. Observed gpt-6.2-sol and gpt-6.3-astra text workflows are not qualification of all model capabilities. Installation metadata does not automatically upgrade any score. Both package reports remain PARTIAL.

**AreXoN additions explicitly absent in the assessed scope (8):** UCF-005, UCF-013, UCF-021, UCF-023, UCF-029, UCF-037, UCF-047, UCF-066. Native capabilities may remain inherited.

**AreXoN additions with UNKNOWN completeness (21):** UCF-002, UCF-003, UCF-007, UCF-015, UCF-016, UCF-018, UCF-027, UCF-034, UCF-035, UCF-039, UCF-041, UCF-049, UCF-061, UCF-062, UCF-064, UCF-072, UCF-073, UCF-074, UCF-075, UCF-078, UCF-079. Missing proof is not absence. The 17 extra topic/interaction additions are also UNKNOWN.

**Strengths and limits:** native Codex supplies the documented execution/client/model foundation inherited by both combinations; local version conformance is separate. ECC supplies concrete specialist guidance and selected lifecycle/memory/hook components; native activation and task quality are not inferred. AreXoN supplies tested local typed integrity, context/state/evidence and coordination subsets; platform, distribution and remaining functional scope are incomplete.

**Proven exclusivity:** none established by positive absence evidence in both other components. UNKNOWN cannot prove uniqueness.

**Conditional target:** Future C assumes all original 87 scopes reach their declared acceptance, while holding today’s native/ECC snapshots fixed. Extra topics do not automatically become complete; this is neither a release promise nor an implemented score.

**Unexecuted:** matched 27-task benchmark; visual browser rendering, keyboard interaction and mobile layout (browser host unavailable). Static HTML/links/contrast and generator tests are separately recorded, and do not replace those checks.

[Interactive report](functional-comparison.html) · [Raw cells](functional-comparison.json) · [CSV with bounds and qualifications](functional-comparison.csv) · [Calculated summaries](functional-comparison-summary.json)
