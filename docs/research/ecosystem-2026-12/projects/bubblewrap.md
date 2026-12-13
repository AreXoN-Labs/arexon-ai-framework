# bubblewrap: project assessment

Overall qualification: **PARTIAL**. Tier **B**. Targeted specialist assessment; source and document scope explicitly bounded.

Official documentation entry: [https://github.com/containers/bubblewrap](https://github.com/containers/bubblewrap). This entry is a navigation link, not an assertion that all live pages were audited. Behavioral conclusions use the pinned sources below.

## Source, version and maintenance

- [containers/bubblewrap](https://github.com/containers/bubblewrap/tree/10041dc38b56305317862a0f69d61f8f2113f774): `10041dc38b56305317862a0f69d61f8f2113f774`, branch `main`, observed `2026-12-13T08:39:49.941500+00:00`. Archived flag: `False`; last pushed metadata: `2026-11-25T09:11:36Z`. GitHub latest-release metadata: `NOT_RUN/none`. It does not version this HEAD snapshot. API license classification: `NOASSERTION` (non-authoritative; see licensing below). Selected files: **6** of **58** enumerated blob paths. README evidence: `E-bubblewrap-001`.

Maintenance has two independent inputs: timestamp/archived API metadata above and the pinned README statements below. Neither a recent push nor an archived flag establishes security support. Manifest versions, engines, direct/dev/optional requirements and their evidence IDs are in [manifest observations](../manifest-observations.json); dynamic or monorepo versions are not guessed.

## Architecture and implementation languages

Linux C utility constructs namespace/mount/seccomp sandbox environments from caller arguments; not a complete ready-made policy.

Primary language metadata: C. This is not an exhaustive language census.

## Security and permissions

README explicitly makes the caller responsible for security policy. Bind mounts, network/socket exposure and privileges determine protection.

## Context, memory and agents

No model context feature; filesystem/process boundary may protect a context-consuming host.

No semantic memory or workflow checkpoints; host must persist state outside ephemeral execution.

Execution primitive for arbitrary tools, not an agent framework.

## Installation, updates, requirements and dependencies

Linux namespaces and distribution packages/Meson build. No binary launched or host policy changed.

Linux kernel namespace/security facilities and build/system libraries.

## Testing and verification

Selected test source files: **0**; selected CI configurations: **0**. These are source/configuration observations, not passing executions. External unit/integration/system tests, installation tests, benchmark scores, OS behavior and model/API requests: **NOT_RUN**. No external code was executed. If no test source is selected, test coverage is **not assessed**, not zero. Numerical performance/quality claims in README are upstream claims only.


## Capability evidence

| Capability | Evidence level | Source section | Bounded observation |
| --- | --- | --- | --- |
| CAP-021 | I | [`bubblewrap.c:44`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/bubblewrap.c#L44) | Linux namespace construction; caller policy controls boundaries. |

Levels: D documented/procedural, I selected implementation, S normative schema/specification, T test source (unexecuted). No level here means runtime qualification. Full mapping dependencies, limitations and use modes are in [the capability implementation register](../capability-implementations.csv).

## Licensing and reuse boundary

Root LICENSE and source SPDX control scope; bubblewrap.c declares LGPL-2.0-or-later while bundled COPYING contains LGPL2.1 text. Preserve LGPL obligations; do not relabel as MIT.

Independent design and optional integration are research possibilities. Code/prompt/test/data copying is not authorized by this assessment. Transitive dependencies, artifacts, datasets, model weights, trademarks and service terms require exact-component review before reuse. See [licensing](../licensing.md).

## Limitations and potential AreXoN usefulness

No escape, privilege or portability test. Cannot provide native macOS/Windows isolation without a separate adapter/VM strategy.

Consider a policy-to-execution adapter with negative filesystem/network/process tests and declared platform support.

This is a research opportunity, not an architecture decision or implemented AreXoN feature.

## Selected source register

Each entry is a byte-verified source file; semantic review is limited to cited boundaries and selected sections. The number of files acquired is not the number of files exhaustively audited.

- [`README.md`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/README.md#L1) — `E-bubblewrap-001`; documentation/procedure.
- [`COPYING`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/COPYING#L1) — `E-bubblewrap-002`; license/notice declaration.
- [`bubblewrap.c`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/bubblewrap.c#L1) — `E-bubblewrap-003`; implementation.
- [`meson.build`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/meson.build#L1) — `E-bubblewrap-004`; manifest/build configuration.
- [`LICENSE`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/LICENSE#L1) — `E-bubblewrap-005`; license/notice declaration.
- [`COPYING.LIB`](https://github.com/containers/bubblewrap/blob/10041dc38b56305317862a0f69d61f8f2113f774/COPYING.LIB#L1) — `E-bubblewrap-006`; license/notice declaration.
