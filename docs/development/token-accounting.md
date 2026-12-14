# Token accounting

The recorded `daily-doc-03/usage.json` snapshot reports these counters:

| Counter | Tokens |
| --- | ---: |
| `input_tokens` | 1,314,908 |
| `cached_input_tokens` | 1,193,344 |
| `output_tokens` | 5,808 |
| `reasoning_output_tokens` | 1,563 |
| `total_tokens` | 1,320,716 |
| `cache_write_input_tokens` | 0 |

Cached input is a subset of input; reasoning output is a subset of output.
Neither subset is added again. Python verified:

- Total: 1,314,908 + 5,808 = 1,320,716.
- Uncached input: 1,314,908 − 1,193,344 = 121,564.
- Non-reasoning output: 5,808 − 1,563 = 4,245.

Cache-write input is recorded as zero; this does not establish a general absence
of cache writes beyond this observation.

The scope is `CODEX_REPORTED_SESSION_TOTAL`, observed across 26 usage samples.
These are session totals, not a per-task delta; summing cumulative samples would
double-count usage. Job linkage is `RECORDED_LAUNCH_PROMPT_NOT_OBSERVED`, so the
record does not establish exclusive attribution to the prepared task.

`child_usage` is `UNKNOWN`: inclusion of child-agent usage is unverified. Do not
claim either complete child coverage or exclusion, or add child totals without
reconciliation.

The source is local Codex session event records, without provider cryptographic
or billing attestation. The bounded snapshot excludes later log growth. These
counters alone establish neither cost, savings, nor comparative performance.
