# Stage 03 checkpoint

Historical proposal/checkpoint. [Stage 03 acceptance closure](stage-03-acceptance.md) supersedes pending merge/authorization statements below; research qualification and limitations remain unchanged.

Observed 2026-12-13 UTC. Authorized: close accepted Stage 02 PR #4 and publish an
independently reviewed Stage 03 requirements/research PR. Stage 04, final
architecture and framework implementation remain outside authorization.

Accepted PR #4 head `be904561a8085567ae3503e6d97347976bd358f9` was unchanged,
reviewed, conflict/thread-free and green on all three required checks. Normal merge
produced `dbbf23a95dd5f9a1418d12312e875de5d20cd713`; all three post-merge workflows
PASS; local main/origin main synchronized clean before this topic branch.
[Acceptance closure](stage-02-acceptance.md).

Current topic: `research/stage-03-capability-matrix`. Frozen public inputs remain
128 files / 10,865 records at that merge base, independently reconstructed from Git
objects. Current proposal: 88 entries / 87 potential target behaviors / 1 exclusion;
10,732 mapped / 133 excluded / zero unaccounted source records; all inherited
qualification limits retained. The [report](stage-03.md) and [research guide](../research/unified-capabilities/README.md)
link all datasets, documentation, tests, review and limitations.

Original research validator: 20 test cases PASS (1 positive / 19 negative); no
external runtimes, installers, models, hooks or observers executed. Complete-stage
independent closure and final exact outgoing content/history scan, commit/push/PR
and CI are recorded in [review](../research/unified-capabilities/review.md) and the
PR's final verification snapshot as they become observed. That external snapshot
supersedes prepublication remaining-work wording here. A committed checkpoint
cannot contain its own final SHA; use enclosing commit plus live PR head/checks.

Next owner gate: accept the Stage 03 PARTIAL proposal and unresolved limitations.
Do not merge its PR or start Stage 04 automatically. Unknown rights do not become
reuse permission. Functional parity, native support and benchmarks remain NOT_RUN;
ECC isolation admission remains BLOCKED. No changes were made to global or private
project installations/configuration. Machine-specific caches, reversible preservation
of pre-existing unrelated files and raw working evidence remain ignored/local.
