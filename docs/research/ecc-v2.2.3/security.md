# Security and trust-boundary analysis

Status: **PARTIAL**. Source/selected-test assessment, not an exhaustive penetration
test or certification. No hook, installer, real provider, remote worker or paid
service was activated. Public source was examined independently of installed
private adaptations.

| Boundary | Evidence | Assessment and limit |
| --- | --- | --- |
| Managed containment | [scripts/lib/path-safety.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/path-safety.js#L88); LOCAL-07 | Symlink-aware trusted-root guard throws outside root; 12 selected assertions passed. Does not sandbox arbitrary processes |
| Ownership | [scripts/lib/install/ownership-guard.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install/ownership-guard.js#L40) | Preserves unowned destinations and checks prior state target; lifecycle safety is not a host permission system |
| Concurrent writes | [scripts/lib/install/guarded-write.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/install/guarded-write.js#L32) | Destination validation, no-follow where available, descriptor identity and expected digest checks; lines 89–90 explicitly disclaim CAS against arbitrary editors |
| Hook activation | [scripts/lib/hook-flags.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/hook-flags.js#L65) | Enable flag, profiles and disabled IDs; defaults/environment precedence matter; these controls are not isolation |
| Hook errors | [scripts/hooks/run-with-flags.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/hooks/run-with-flags.js#L267) / [scripts/hooks/run-with-flags.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/hooks/run-with-flags.js#L293) | Some run/outer errors exit 0; legacy process failures return 1. No universal fail-closed claim |
| Hook input | [scripts/hooks/hook-input.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/hooks/hook-input.js#L1) | Bounded/truncation-aware input; policy differs by hook and does not establish prompt-injection immunity |
| Local servers | [scripts/lib/loopback-guard.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/loopback-guard.js#L46); LOCAL-08 | Host/Origin checks address rebinding/cross-site requests; absent Origin allowed. Not remote multi-user authentication |
| Memory | [scripts/lib/memory-vault.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/memory-vault.js#L321) / [scripts/lib/memory-vault-format.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/memory-vault-format.js#L282) | Trusted roots, create-only saves and suspected-secret rejection; patterns cannot prove all sensitive content absent |
| Python tools | [src/llm/tools/executor.py](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/src/llm/tools/executor.py#L23) | Generic model-facing failures separate raw diagnostics; registered callable authority still belongs to caller |
| Candidate evaluation | [scripts/lib/eval-harness/gate.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/eval-harness/gate.js#L3); LOCAL-15/16/17 | Execution refused without verified OS containment. A safe limitation, not an operational sandbox backend |
| Receipts | [scripts/lib/eval-harness/receipt.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/lib/eval-harness/receipt.js#L3); LOCAL-12 | Changed/stale journal, projection and artifact checks; signatures optional. Integrity does not prove correct/truthful execution |
| Reputation | [integrations/aura/README.md](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/integrations/aura/README.md#L63) | Optional external verdict and explicit failure policy; not intrinsic proof of counterparty safety or financial authority |

## Threat and permission model

Prompt/rule packs can request filesystem/network operations but cannot grant host
permissions. Tool/model declarations remain subordinate to the user and executor.
Separate advisory instructions, bounded hooks and enforceable resource grants.

Most MCP templates refer to external executables/services. The catalog's
`ecc-memory-vault` is an explicit exception: its `ecc-memory-mcp` binary maps to
the bundled [scripts/memory-mcp.mjs](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/memory-mcp.mjs#L1)
JSON-RPC implementation. Source presence still does not prove native execution.
Versions, arguments, credentials, data egress and terms need individual review.
Claude's plugin declares no automatically enabled MCP servers, while Codex's
manifest references the root MCP configuration ([.claude-plugin/plugin.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/.claude-plugin/plugin.json#L1),
[.codex-plugin/plugin.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/.codex-plugin/plugin.json#L1)). No live connection was made.

Capture/observer, governance/session hooks, metrics, Rust imports/remotes and
operator actions are distinct data/mutation surfaces. A local path or ignore file
does not establish privacy. Qualify opt-in capture, retention/deletion and export
filtering separately; this audit accessed no private transcripts or credentials.

## Potential problems and research requirements

Critical policy needs an explicit denial/error contract and host-level negative
tests rather than reliance on best-effort exceptions. Qualify dispatcher ordering,
disabling and asynchronous completion: root matcher count hides nested actions
([scripts/hooks/posttooluse-dispatcher.js](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/scripts/hooks/posttooluse-dispatcher.js#L31)). Do not use JavaScript
interception or a caller's trusted flag as OS containment; the gate already refuses
that assumption. Separate update discovery/source verification from reinstall.
Retain read-only inspection for existing state, and resolve package/service rights
before reuse. No untested exploitability, CVE severity, production compromise or
comprehensive absence of vulnerabilities is asserted.
