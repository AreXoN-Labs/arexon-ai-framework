# Strengths, limitations and improvement opportunities

Qualitative judgments below are source-backed. No arbitrary numeric scores,
measured throughput or performance superiority are assigned.

| Dimension | Evidence-backed observation | Limit / opportunity |
| --- | --- | --- |
| Modularity/extensibility | Manifest selectors, separated targets, provider interfaces and schema modules ([scripts/lib/install-targets/registry.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install-targets/registry.js#L1), [src/llm/core/interface.py](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/src/llm/core/interface.py#L1)) | Parallel state/adapter/control-plane designs require compatibility contracts |
| Scalability | Bounded memory file/byte/depth/result traversal ([scripts/lib/memory-vault.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/memory-vault.js#L32)) | Synchronous filesystem/process operations need measured multi-project workloads |
| Reliability | Ownership/descriptor checks, store recovery and receipt rejection ([scripts/lib/install/guarded-write.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install/guarded-write.js#L32), [scripts/lib/context-profile-store.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profile-store.js#L158)) | Hook failures can pass through; cross-store/host crash consistency unqualified |
| Readability/maintenance | Dedicated helpers, tests and generated catalogs aid navigation | Large Rust command/control surface and translation/dependency drift need ongoing review |
| Installation/configuration | Plan/apply, selective modules and explicit hook choice ([scripts/lib/install/plan.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install/plan.js#L1)) | Multiple install channels/global mutation paths demand collision/update/uninstall tests |
| Compatibility | Native payloads and upstream multi-OS/Node/package-manager CI | Presence is not parity; Node >=18 runtime differs from ESLint >=20.19 development engine |
| Security | Concrete containment, ownership and local-server negative cases | Prompt/rule text is advisory; external services and hook failure policy need explicit grants |
| Context/tokens | Lean/full profiles, discovery projections and metadata budgets ([scripts/lib/context-profiles.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/context-profiles.js#L73)) | bytes/4 is not native billing or measured savings; compiler explicitly lacks automatic routing |
| Documentation | 1520 docs/translation files and platform/curation guides | Breadth is not translation fidelity; Codex shortDescription says 281 skills versus canonical 293 ([.codex-plugin/plugin.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/.codex-plugin/plugin.json#L1)) |
| Testing | Many JS suites, separate Python/lifecycle CI and negative receipt/path cases | Selected local tests are narrow; Rust/AURA/native parity and prompt semantics need separate evidence |
| Release/supply chain | Pinned actions, lockfiles, audit/IOC jobs and artifact lifecycle checks | Observed SLSA failure; full rights/notice and release-binary equivalence unresolved |

KEEP useful optional capabilities; IMPROVE contracts, opt-in capture and lifecycle
recovery; REPLACE provider coupling with neutral adapters; REMOVE upstream-specific
branding; ADD rights-chain, prompt-semantic, token/correctness and synthetic leakage
qualification. Each provisional decision is retained in the [matrix](functional-matrix.csv).
Stage 02 must compare alternatives before Stage 03 chooses requirements and Stage
04 approves architecture. No ECC code or runtime module has been adopted.
