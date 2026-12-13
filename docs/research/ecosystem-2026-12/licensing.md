# Licensing and intellectual-property assessment

Overall rights-chain qualification: **PARTIAL**. This is a source-based research
assessment, not a legal clearance or an assertion that root license metadata covers
every component. No external code, prompt, test, dataset, model, binary or installer
is copied into this repository.

Every profile records its observed boundary. [License locations](license-locations.csv)
enumerates 896 license/notice paths from pinned trees; location discovery is not
interpretation of all those files. Selected license bytes/hashes are in the
[evidence register](evidence-register.csv). [Manifest observations](manifest-observations.json)
record selected declared dependencies, not a resolved transitive SBOM.

| Material / primary source profile | Observed terms | Candidate use and unresolved conditions |
| --- | --- | --- |
| Most sampled SDK/host roots (see each profile) | MIT or Apache-2.0 declarations | Independent implementation/concepts or optional integration; code reuse only after exact file/dependency/notices review |
| [MCP specification](projects/mcp-spec.md) and [Registry](projects/mcp-registry.md) | Root declares MIT-to-Apache-2.0 transition: new/consented code/specification Apache-2.0; non-spec docs CC-BY-4.0; unconsented earlier contributions remain MIT | Contribution-level consent/provenance remains unresolved; no blanket MIT/Apache clearance |
| [AutoGen](projects/autogen.md) | Code LICENSE-CODE MIT; documentation/repository LICENSE CC-BY-4.0 | Separate code and documentation attribution; API CC-BY classification does not describe all code |
| [Langfuse](projects/langfuse.md) | MIT core explicitly excludes four EE directory families; EE commercial agreement required | Consider only separately qualified core/adapters; no EE source copying or assumed MIT relicensing |
| [Phoenix](projects/phoenix.md) | Root Elastic-2.0 and manifest, with hosted-service restrictions | Source available does not imply unrestricted open-source/MIT reuse; concepts or separately reviewed integration only |
| [Claude Code](projects/claude-code.md) | All rights reserved/commercial terms at LICENSE.md | No open engine reuse/redistribution established; study public interfaces/concepts only |
| [Copilot SDK](projects/copilot.md) | SDK root MIT; native runtime/service are separate | Native artifacts, license chain, subscription/BYOK and service terms must be verified; no claim runtime is open or closed based only on SDK |
| [Anthropic Skills](projects/anthropic-skills.md) | Sampled PDF/frontend-design/MCP-builder/skill-creator Apache-2.0 at this pin | Retain per-skill licenses/notices; third-party notices include GPLv3 FFmpeg and others; no blanket dependency clearance |
| [OpenAI Skills](projects/openai-skills.md) | Per-skill licensing, sampled installer/creator/curated licenses | Deprecated catalog; successor Plugins not audited. Never infer one skill license licenses every bundle |
| [Bubblewrap](projects/bubblewrap.md) | LICENSE points to COPYING; C SPDX LGPL-2.0-or-later; bundled LGPL texts | Separate LGPL tool/source obligations from AreXoN MIT; exact linking/distribution/modification plan requires review |
| [Daytona](projects/daytona.md) | Current HEAD has no checked-in license; README links historical tag license and says private move | Current absent engine reuse BLOCKED. Do not mix historical tag rights with future private implementation |
| [Ollama](projects/ollama.md), [LLMLingua](projects/llmlingua.md), local AI adapters | Code license independent of weights/tokenizers/native libraries | Record weight/model licenses and hardware/data conditions before use or redistribution |
| [SWE-bench](projects/swe-bench.md), [DSPy](projects/dspy.md), [Promptfoo](projects/promptfoo.md) | Harness/library terms independent of datasets/target repositories/providers | Separately clear fixtures, benchmark data, container images and model/service use |

## Distinct future use modes

- **Independent implementation:** derive requirements/behavior from observations;
  write original code/tests/docs, without copying protected expression. Still check
  applicable patents, trademarks, data and protocol terms when concretizing a design.
- **Architecture concepts:** use an interface or separation pattern as research
  input. This document approves no dependency and grants no right to copied prompts.
- **Integration:** keep an optional external adapter with exact version, artifact,
  service/model requirements, cost/availability and permission boundaries.
- **Code reuse:** only after file-level provenance, component/transitive licenses,
  compatibility, notices, attribution and modification obligations are verified.
- **Separate/restrictive license:** preserve it and isolate the component/terms;
  do not label it MIT merely because AreXoN's original contributions are MIT.

Project intent is free, self-contained open-source software. A free software
license does not promise free hosted inference, storage, hardware, subscription,
network access or a service entitlement. Proprietary/paid services cannot be
assumed mandatory for the core. No reuse approval is issued by this research.
