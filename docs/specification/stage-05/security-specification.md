# Security specification

No mechanism below is claimed implemented in the framework. C02 is a policy/admission
boundary; qualified OS/backend controls enforce process/file/network confinement;
native clients enforce only their actual observed scope. Markdown and a protocol
handshake do not supply technical isolation. Preserve all 18 accepted threat scenarios.

## Startup, paths and secrets

C09's admitted absolute entrypoint starts the exact reviewed interpreter/stdlib and
bootstrap with isolated/no-site or equivalent embedded configuration before any
project read or application import. Ignore caller Python environment/current/user-site
paths, .pth/sitecustomize and unadmitted loader roots. Load only the exact owned
arexon namespace, not all site-packages/cwd. No shell/login or project.env expansion.
Wheel/venv/ordinary console script and `-I` alone are not this qualification. See
[installation](installation-specification.md) for precise vector/manifest/witnesses.

All paths use platform-qualified opened handles rooted in current admitted resources;
reject traversal, symlink/reparse/case/Unicode/archive escapes and concurrent swaps.
Hash/use the same opened bytes and recheck identity at effect/gate boundaries.
No raw user URI, file path or archive name becomes an unrestricted open. Missing
safe platform semantics blocks the affected operation/support claim. Raw secret
values never enter prompts, argv, package metadata, persisted evidence or exports;
future secret use goes through an independently qualified scoped opaque broker.

## Admission and untrusted data

Default deny. Authentication, authorization, component trust, rights and OS confinement
are separate decisions. Trusted grants are nonserializable operation-bound objects
minted only from actual actor/host policy/current resource/action/config/source state.
Imported Permission/approval/review/budget/install records remain data. Exact digest
trust does not authorize an arbitrary side effect. Mutation, scope change, revocation
or operation expiry invalidates old approval; no silent widening or permissive fallback.

Only original reviewed core and admitted runtime libraries execute in-process.
Untrusted public/private/user package or adapter code never imports into core.
Configuration/Markdown/source/tool output are bounded data; do not evaluate tags,
templates, embedded commands or auto-import referenced resources. Executable extensions,
arbitrary commands, hooks and native startup require a qualified isolated worker/
outer boundary and explicit grants; unavailable confinement blocks execution.

Codex supervision requires preflight of all effective config and ambient MCP/hook/
plugin/skill executable identities, clean explicit environment/state, no native trust
import/global config mutation and outer containment of the entire local child tree.
Native sandbox flags alone cannot qualify ambient startup. Remote endpoints need
separate egress/auth; they are outside local process containment. MVP handoff stays inert.

## Publication, updates and failure behavior

Prepare exports only to new owned destinations with explicit scope. Public send/push
requires exact outgoing content/new-history review and destination authority; preview
never sends. Redact synthetic/private canaries without printing suspected values.
Do not label redacted/truncated mandatory instructions as full original delivery:
block the affected completeness claim instead. Finite scanning is not a guarantee.

Updates require immutable admitted metadata/artifact, publisher trust bootstrap,
signature/key rotation and anti-rollback qualification before apply. Digest alone is
not publisher authenticity. No automatic network lookup/install/repair/update or
observer/scheduler starts in MVP. Rights/notice/transitive/runtime/model/data/service
intake remains separate from choosing a useful concept or MIT project license.

Errors are bounded redacted OperationEnvelope diagnostics; do not echo raw exceptions,
argv, secrets or private payload. Cancellation retains observed effects/usage; unknown
acknowledgment blocks replay. Same-user/root/OS/runtime compromise and arbitrary
external host actions remain residual threats, not solved by in-process policy.
All actual startup/path/isolation/attack/platform/recovery tests await implementation.

## Fixed action vocabulary and grant lifetime

[action-policy.json](action-policy.json) is the authoritative initial action register, mirrored exactly by Permission.action and package requested_actions schemas. C02 recognizes only these initial action IDs. Unknown action IDs are
UNSUPPORTED before evaluation; a requested action is never an allow rule. The
operator's current host ceiling and authentication apply to every row.

| Action | Exact boundary | MVP behavior |
| --- | --- | --- |
| runtime.inspect | Admitted runtime/app manifest only | Read-only, no project/global/client scan |
| project.resolve | Explicit registered project locator/root identity | No recursive/global discovery or registration |
| source.read | Current opened source under a named admitted root | No retention or write permission |
| source.retain | Exact source bytes, owned target and retention policy | Separate explicit request; metadata-only default |
| metadata.read | Exact bundle/client descriptor/resource manifest | No executable import/activation/native launch |
| state.read | One registered project store and query scope | No implicit create/migrate/write |
| state.write | Named operation, expected revision/generation/fence | Typed internal operation only, never raw SQL |
| state.create | New absent owned project namespace and exact plan | Explicit init apply; collision rejects |
| evidence.attach | Exact imported record/artifact digest | Stores untrusted claim, does not verify it |
| evidence.evaluate | Admitted built-in checks over exact scope | Cannot accept an arbitrary runner/expression |
| review.attest | Authenticated local operator, exact author/artifact/check scope | Records actual assurance limits; no JSON identity import |
| config.trust | Exact declared config-role digest | No new grants and no global rewrite |
| export.prepare | Exact sources/destination/rights/privacy plan | New owned inert output only; no public send |
| publication.send | Exact outgoing bytes/new history/destination | External operation unsupported by MVP; preview does not send |
| install.apply | Exact admitted app artifact and absent owned target | Trusted external BP01 installer only; no package scripts |
| execution.launch | Exact executable/argv/child-tree/network/secret scope | Future; UNSUPPORTED without separate qualification |

A live grant exists only inside the admitted process and operation, with a monotonic
expiry no later than its bounded operation deadline (maximum 600,000 ms). It binds
actor/host policy, action, root/handle, project instance, source/config identities,
expected revision/generation/fence and current cancellation state. Recheck before
commit/effect. Permission.expires_at is an audit observation, not the live expiry
clock. Cross-process work requires fresh admission; never pickle/JSON a grant.
Uninstall/backup/migration require their own exact external maintenance plan and
qualified operator boundary until explicit command contracts are implemented.

Port authorization prose uses descriptive resource/role shorthand (e.g. export.write
means export.prepare plus exact owned-target admission; telemetry.read means scoped
state.read). These strings are not additional accepted Permission.action aliases.
Rights/credential/benchmark inspection decomposes into metadata.read/source.read/
state.read within the declared scope; internal observer/reviewer roles remain an
additional check. Generic source/package scope is not a wildcard permission.
