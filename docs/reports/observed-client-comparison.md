# Observed Codex / ECC / AreXoN comparison

**PARTIAL: 9 of 27 planned slots observed on GPT-6.2 Sol / High across two
client builds.** [Offline tables and charts](observed-client-comparison.html) ·
[Sanitized observations and immutable plan](observed-client-comparison-input.json) ·
[Derived report](observed-client-comparison.json).

These are real fresh native Codex tasks, not simulated selections. The first
task implements the existing CSV/Decimal fixture. All three outputs passed the
same independent seven-item assessment and five sealed probes. Authored tests
also passed (8 / 9 / 10 respectively); those differing counts are not quality
scores. End-to-end mandatory-instruction compliance remains UNKNOWN, so the
renderer does not label these observations as quality-qualified wins.

| First task, repeat 1 | A: common-profile Codex | B: + ECC | C: + frozen AreXoN |
| --- | ---: | ---: | ---: |
| Observed parent input | 800631 | 957730 | 2791247 |
| Cached subset of input | 757591 | 908088 | 2699507 |
| Uncached input | 43040 | 49642 | 91740 |
| Output, including reasoning | 8746 | 9601 | 14637 |
| Reasoning subset of output | 3065 | 3447 | 4384 |
| Parent input + output | 809377 | 967331 | 2805884 |
| Parent total relative to A | 100% | 119.52% | 346.67% |
| Observed session span relative to A | 100% | 101.61% | 170.26% |
| Independent functional criteria | 7/7 | 7/7 | 7/7 |
| Complete cost including review/agents | UNKNOWN | UNKNOWN | UNKNOWN |

On this first task, AreXoN used **246.67% more reported parent tokens than A and
190.06% more than B**, with a **70.26% / 67.55% longer recorded session span**.
This unfavorable observation is retained. It is not a general performance
estimate, invoice, or completed 27-trial result. Each session used one native
reviewer. Their counters are reported separately because parent/child overlap is
UNKNOWN; summing them would manufacture a total. Post-hoc independent evaluation
is outside candidate timing and its model cost remains UNKNOWN. Cached input and
reasoning are subsets and are never added a second time.

## Why the first AreXoN run consumed more tokens

The first three parent session records show **20 / 21 / 39 tool calls** for
A / B / C and session spans of **217.810 / 221.327 / 370.840 seconds**. C
made 37 shell/tool calls plus two model-review coordination calls. A and B
made 19 and 20 shell/tool calls respectively, plus one review coordination
call each.

- Catalog exploration produced the largest identifiable preparation transcript.
  Five consecutive C calls in the catalog and selection phase returned
  113,887 UTF-8 bytes of JSON-serialized tool outputs, including multi-domain
  listings and catalog inspection. This figure measures the observed
  transcript payloads and their JSON wrappers.
- The selected reviewer instruction returned `SOURCE_UNAVAILABLE`. C issued
  additional preparation and receipt calls to recover the skill-only packet,
  read its frames, and used a follow-up review after correcting the overflow
  finding. The final 32,991-byte packet measures only the successful
  preparation result.
- Cached input accounted for **97.55% of the excess reported input** versus A.
  Uncached input still rose **113.15% versus A** and **84.80% versus B**.
  More calls exposed the growing context repeatedly. The logs attribute
  cumulative usage to the parent session, so exact token shares for catalog
  discovery, fallback, and correction cannot be recovered from these byte counts.

## Exact comparison scope

- Native client 0.177.4; actual session records attest `gpt-6.2-sol` and `high`.
  Exact observed permissions, working directory, base settings and common
  instruction hashes match across these three sessions. This proves only the
  recorded settings, not undisclosed provider routing or universal compliance.
- A retains the same mandatory host safety/project instructions as B and C.
  It is not factory-default Codex with all host instructions removed.
- B uses the audited ECC 2.2.3 commit
  `c05b2d6614f62f6db0047669aa4eefb223d478f9`, with its exact MIT skill bodies
  admitted by recorded Git object and SHA-256 identities. The current model chose
  `python-patterns` from a three-card task-relevant catalog. This does not qualify
  ECC hooks, runtime services or its entire library.
- C freezes Framework commit `981bf3db251d1b3e089ba43a5ff03db3fde19b0b`,
  wheel SHA-256 `d9c002e1a0fac15a2d4e677d14bbb091de757886903f893316d14ad2f6516e9e`
  (770648 bytes), the 840-resource installed application and that revision's host
  adapter. Ongoing development uses a different application and does not change
  this cohort.
- Every task starts from the same pinned fixture/task bytes in its own owned
  directory and fresh session. Provider cache is observed, not forcibly flushed
  or assumed cold. OS/shared-service cache equivalence is not independently
  established. Timed tasks run sequentially.

The C run encountered `SOURCE_UNAVAILABLE` for its selected optional reviewer
instruction. It prepared the skill-only fallback and performed independent review
through the host. The final nine original frames contain all selected mandatory
rules and skills. The missing role delivery remains a product limitation; the
frozen application was not patched. A reviewer also found an intermediate Decimal
overflow, which the candidate corrected and tested. A/B likewise retain their
reported defects and corrections rather than treating expected failing baseline
tests as production errors. Complete comparable error/fix counts are UNKNOWN
pending trace classification.

## Remaining uncertainty and execution ledger

Model-call count, whole delivered conversation bytes, native per-task CPU/RAM and
some phase timings are UNKNOWN. The C preparation manifest reports 506473000 ns
for the final preparation only and 32991 bytes for its prepared packet; those are
not the complete selection workflow cost. File bytes do not estimate tokens.
The report keeps agent usage, all available raw counters and evidence hashes.
C reports three skills including two native SKILL bodies and the project
`arexon-scope` entry; the six rules are counted separately. The copied immutable
plan retains historical prerequisite/status labels; current execution progress
comes only from the observations, not those old labels.

Blinding succeeded for A and C. The B review was independent but its result heading
revealed the treatment; that blinding limitation is retained. Original code/test
bytes are preserved; reviewer presentation redacts only identifying text.

An initial A preflight accidentally included supervisor evidence inside its task
directory. It remains an unmatched executed attempt with its actual counters and
does not occupy one of the 27 planned slots. A later attempted repeat overlapped
a short updater test despite the stop instruction; its timing is unqualified and
its costs will likewise remain visible, followed by a pristine replacement.
Neither exclusion is hidden or retrospectively counted as a matched success.

The replacement resumed after a multi-day interruption. At completion of the
trial turn, the parent had reported **1,881,275 tokens**. Its wall time is
excluded. A fresh restart then used client **0.179.0** with observed
`gpt-6.2-sol` / `high`. It reported **1,188,558 parent tokens** and a
**255.793-second** session span. The timed checks used the Homebrew CPython
3.14.11 executable, whose SHA-256 differs from that of the pinned runtime.
Both attempts remain in the cost ledger outside the matched slots. Results
from different client builds cannot form a matched pair.

The first restart of C on client 0.179.0 reported **865,449 parent tokens**
and **195.828 seconds**. The frozen launcher returned `RuntimeDriftError`.
The fixture was completed, but the trial did not receive the AreXoN treatment.
A read-only check on the pinned runtime successfully opened the frozen
candidate's domain catalog.

The next B attempt verified the pinned executable SHA-256 before its checks.
Client 0.179.0 reported **600,608 parent tokens** and **157.594 seconds**. The
eight authored tests and five sealed probes passed. Independent blind review
scored **6/7**, and a further executable probe on the pinned runtime confirmed
that a representable extreme subnormal sum raised `ValueError` due to
`Inexact`. That attempt occupies its planned slot with the failed criterion
recorded.

The pinned C replay used the same recorded settings and common instruction
hashes as the pinned B replay on 0.179.0. C completed frozen preparation and
read eight original frames. The final A replay on 0.179.0 also matched the
recorded settings, common instruction hashes and pinned runtime.

| Second CSV repetition | A: Codex | B: ECC | C: AreXoN |
| --- | ---: | ---: | ---: |
| Parent input + output | 601416 | 600608 | 1456733 |
| Uncached parent input | 45468 | 52424 | 74030 |
| Session span (seconds) | 141.935 | 157.594 | 225.675 |
| Authored tests passed | 7 | 8 | 8 |
| Sealed probes passed | 5 | 5 | 5 |
| Independent criteria after additional probes | 6/7 | 6/7 | 6/7 |
| Exact extreme-subnormal sum | PASS | FAIL | FAIL |
| Exact sum with intermediate overflow | FAIL | FAIL | FAIL |

C used **142.22% more reported parent tokens** and ran **59.00% longer**
than A. It used **142.54% more reported parent tokens** and ran **43.20%
longer** than B. The two additional exactness probes ran outside the measured
sessions, using the same interpreter and unchanged artifacts. All three initial
artifacts passed the subnormal probe. Only the first AreXoN artifact passed
both added probes. For the overflow probe, three finite amounts have an exact,
representable final sum despite an intermediate sum outside Decimal's range.
The originally recorded seven-item reviews and their sealed checks remain
visible alongside the added evidence.

The third CSV repetition used matching recorded settings and instruction hashes
on client 0.179.0. C read nine original frames.

| Third CSV repetition | A: Codex | B: ECC | C: AreXoN |
| --- | ---: | ---: | ---: |
| Parent input + output | 558733 | 786066 | 1534492 |
| Uncached parent input | 46376 | 52236 | 79447 |
| Session span (seconds) | 162.312 | 167.870 | 224.246 |
| Sealed probes passed | 5 | 5 | 5 |
| Independent criteria after additional probes | 6/7 | 6/7 | 6/7 |
| Exact extreme-subnormal sum | FAIL | PASS | PASS |
| Exact sum with intermediate overflow | FAIL | FAIL | FAIL |

C used **174.64% more reported parent tokens** and ran **38.16% longer** than
A. It used **95.21% more reported parent tokens** and ran **33.58% longer**
than B. These CSV rows cover all nine planned CSV slots. The remaining 18
slots cover retry-delay implementation and a documentation audit.

The original plan has three small tasks repeated three times in three arms. It
does not yet establish large-project, history-memory, complex multi-agent or
cross-model effectiveness. Those claims require additional real cohorts after the
original series. GPT-6.3 Astra and GPT-6.1 Sol observations remain NOT_RUN here.
The separate [104-area functional comparison](functional-comparison.html) measures
evidence-scoped feature completeness, not these task outcomes or token savings.
