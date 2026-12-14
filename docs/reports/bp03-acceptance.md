# BP03 acceptance and durable artifacts

Owner accepted **0.1.0a3**, qualification **PARTIAL**, exact PR10 source
`bbf5ed99da305b8935f785559286779be1e07b70`. Final read-only independent AI review
matched that revision, with no open reviewed blocker. It was not a human GitHub
approval. All three required checks and five product jobs succeeded in
[accepted CI](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49142331683).
No unresolved review threads or merge conflicts were present. The final publication
scan covered41paths/718448B, source and new history; no finite-pattern finding.
Original MIT contributions only; build/runtime/vendor rights limits remain open.

[PR10](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/10) was merged through
normal protected merge, no bypass, at merge commit
`bcb362febeeb7ce22f70d8ca3a9fda78ba63292c`. Three required checks and all five product
jobs succeeded after merge in [product CI](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/49144263411).
Local main was fast-forwarded to that exact origin/main with a clean tree before
creating the BP04 branch.

[Pre-release v0.1.0-alpha.3](https://github.com/AreXoN-Labs/arexon-ai-framework/releases/tag/v0.1.0-alpha.3)
preserves16assets,336394B, including five original per-cell wheel/report ZIPs,
SHA256SUMS, manifest, independent review, resource measurements/comparison, license,
installation/uninstallation/usage, technical scope and limitations. A separate
read-only reviewer checked all assets before publication. After publication all16
were re-downloaded and matched byte-for-byte; the tag targets the accepted source
and isPrerelease=true. No PyPI, runtime, build backend or vendor publication.

Linux three versions retain29BP01PASS/29BP02PASS/22BP03PASS+2N/A. macOS retains the
required BP01 cache SKIP; Windows retains10BP02+15BP03 required skips. Four older
platform/interpreter cells remain blocked. No native instruction delivery, skill
activation, agent launch, full functional ECC parity or final benchmark is qualified.
All prior limitations survive acceptance and archival. Release retention remains
subject to GitHub availability and deletion; checksums identify bytes, not a publisher.
