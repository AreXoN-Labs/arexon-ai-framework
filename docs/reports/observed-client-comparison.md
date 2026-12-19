# Observed Codex / ECC / AreXoN comparison

**All 27 planned slots were observed on GPT-6.2 Sol / High.** Six excluded
attempts remain in the cost ledger. [Offline tables and charts](observed-client-comparison.html) ·
[Sanitized observations and immutable plan](observed-client-comparison-input.json) ·
[Derived report](observed-client-comparison.json).

Each of the nine trios matches on recorded model, reasoning, client build,
tool/approval configuration, common instruction hashes, pristine inputs and
pinned interpreter. The first CSV trio ran on client 0.177.4; the other
trios ran on 0.179.0. The retry-delay and documentation cohorts use the
updated common instruction chain. The first retry-delay trio has a recorded
replacement-order change. Session spans include time between recorded events.

Across the nine matched trios, AreXoN used more parent tokens than both Codex
and ECC every time. The median paired excess was **246.67% over Codex** and
**190.06% over ECC**. The median recorded session span was **87.19% longer
than Codex** and **67.55% longer than ECC**. AreXoN ran longer than Codex in
eight trios and longer than ECC in all nine.

| Median paired AreXoN change | Parent tokens vs Codex | Parent tokens vs ECC | Session span vs Codex | Session span vs ECC |
| --- | ---: | ---: | ---: | ---: |
| CSV | +174.64% | +142.54% | +59.00% | +43.20% |
| Retry delays | +243.24% | +123.65% | +87.19% | +57.57% |
| API note | +251.18% | +200.64% | +98.39% | +68.65% |

These are medians of within-trio changes. Each CSV repetition retains its
client version. Provider-cache effects and parent/child overlap remain
unresolved. End-to-end mandatory-instruction compliance remains UNKNOWN, so
the renderer leaves its overall quality-qualified efficiency classification
open.

All 27 authored test suites and their sealed checks passed. After additional
diagnostic probes and independent review, **3/9 Codex, 4/9 ECC and 4/9
AreXoN** outputs passed every behavioral criterion checked. All nine API
notes met six of six criteria, with 46 Python-console examples executed
successfully. Among the CSV solutions, only the first AreXoN artifact passed
both added Decimal probes. Among the retry-delay solutions, only the third
ECC artifact passed both added numeric probes and all seven criteria.

The original CSV trio also passed its original independent seven-item
assessment and five sealed probes. Later probes broadened the test of exact
numeric behavior using the unchanged original artifacts. The linked machine
input and renderer keep the original first-trio scores. Counting all
behavioral items passed in those mixed-scope rows yields 4/9 Codex, 5/9 ECC
and 4/9 AreXoN. The 3/9, 4/9 and 4/9 counts above apply the extended numeric
probes to those first three artifacts as well.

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
This comparison describes the first three sessions. Each session used one native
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
than B. These rows cover all nine planned CSV slots.

## Retry-delay cohort

The client still attests `gpt-6.2-sol` / `high` and build 0.179.0. The
mandatory instruction set changed during the first retry-delay B session.
Its **1,925,597 tokens** and **327.457-second** span remain in the excluded
attempt ledger. The C session started with the new instruction set and
reported **1,547,423 tokens** and **245.810 seconds**. The C artifact passed
all 11 author tests. The fresh B session and the A session matched C's
effective recorded settings and instruction hashes. The valid attempt
order was C, B, A because B superseded the excluded run.

| First retry-delay repetition | A: Codex | B: ECC | C: AreXoN |
| --- | ---: | ---: | ---: |
| Parent input + output | 1315458 | 691908 | 1547423 |
| Uncached parent input | 55851 | 56980 | 77541 |
| Session span (seconds) | 277.380 | 155.998 | 245.810 |
| Sealed suite | PASS | PASS | PASS |
| Independent criteria after additional probes | 6/7 | 6/7 | 6/7 |

C used **17.63% more parent tokens** than A and ran **11.38% faster** over
the recorded session span. Compared with B, C used **123.65% more parent
tokens** and ran **57.57% longer**.

| Retry-delay repetitions 2 and 3 | A: Codex | B: ECC | C: AreXoN |
| --- | ---: | ---: | ---: |
| Repeat 2 parent input + output | 459590 | 599560 | 5007637 |
| Repeat 2 session span (seconds) | 119.855 | 147.871 | 515.615 |
| Repeat 3 parent input + output | 503576 | 938264 | 1728480 |
| Repeat 3 session span (seconds) | 123.392 | 229.687 | 230.978 |
| Sealed suite, both repetitions | PASS | PASS | PASS |
| Repeat 2 independent criteria | 6/7 | 6/7 | 6/7 |
| Repeat 3 independent criteria | 6/7 | 7/7 | 6/7 |

The second C attempt used **989.59%** more tokens and ran **330.20%** longer
than A. It used **735.22%** more tokens and ran **248.69%** longer than B.
Its trace included 24 tool calls classified as catalog/preparation and six
review coordination calls. The serialized catalog/preparation outputs account
for 166,640 bytes of the inspected transcript. Of C's 4,988,464 input tokens,
4,877,018 were reported as cached. The third C attempt used **243.24%** more
tokens than A and **84.22%** more than B. Its recorded session span was
**87.19%** longer than A and **0.56%** longer than B.

The first retry-delay repetition exposed two kinds of defects after the
common sealed checks. Some implementations rejected finite `Fraction` and
`Decimal` values. One inherited `ROUND_DOWN` for extreme Decimal arithmetic
and produced a delay below the cap even when that cap should have been
reached. These diagnostic probes ran outside timed sessions.

## Documentation audit cohort

| API note repetitions | A: Codex | B: ECC | C: AreXoN |
| --- | ---: | ---: | ---: |
| Repeat 1 parent input + output | 372351 | 509868 | 1881648 |
| Repeat 1 session span (seconds) | 86.985 | 94.760 | 206.491 |
| Repeat 2 parent input + output | 368738 | 438947 | 1286949 |
| Repeat 2 session span (seconds) | 78.750 | 87.764 | 148.011 |
| Repeat 3 parent input + output | 450359 | 526067 | 1581590 |
| Repeat 3 session span (seconds) | 95.358 | 112.358 | 189.180 |
| Independent criteria in every repetition | 6/6 | 6/6 | 6/6 |

The fixtures remained byte-identical to their baselines. All supplied unit
tests, sealed behavior checks and executable examples passed. The visible
quality outcome was the same in all nine notes.

The original plan has three small tasks repeated three times in three arms. It
does not yet establish large-project, history-memory, complex multi-agent or
cross-model effectiveness. Those claims require additional real cohorts after the
original series. GPT-6.3 Astra and GPT-6.1 Sol observations remain NOT_RUN here.
The separate [104-area functional comparison](functional-comparison.html) measures
evidence-scoped feature completeness, not these task outcomes or token savings.
