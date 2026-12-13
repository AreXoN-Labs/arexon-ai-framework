# Security architecture

Status: **PARTIAL design; enforcement/penetration/platform tests NOT_RUN**. The
threat model is in [threat-model.md](threat-model.md); ADRs 006/011/012/017/018 bind
the major boundaries. Markdown instructions guide behavior but do not isolate code.

## Separate controls

| Control | Decision / enforcing boundary |
| --- | --- |
| Authentication | C02 resolves a scoped principal/credential reference; local trusted process identity is distinct from a self-reported remote user |
| Authorization | C02 evaluates explicit action/resource grants, purpose, current digests, expiry and project; default deny |
| Component trust | Exact code/data/bundle/artifact identity and rights admission; trust is not a wildcard permission |
| OS confinement | Qualified C05 backend/worker boundaries for files/processes/network/resources; absent backend blocks untrusted execution |
| File access | Narrow read/write roots and ownership; opened-handle identity, no traversal/symlink/reparse escape or path-only approval |
| Network | Off for offline core; separately granted destination/protocol/port/purpose, bounded redirects/DNS handling and no inherited unrestricted worker egress |
| Commands | No arbitrary MVP commands; later typed intents/argv, no shell interpolation, ownership/budget/cancellation and confinement |
| Secrets | Opaque references to separately qualified OS stores/broker; never package metadata, prompt context, command line, telemetry or public evidence |
| Extensions | Metadata-first, rights and grants; executable resources out of process only, installation distinct from activation |
| Publication | Explicit destination/content/history review and scoped approval; export preparation does not send anything |
| Updates | Immutable source/artifact admission, trusted release identity and owned plan; discovery cannot authorize apply |

## Startup trust boundary

C09's qualified entrypoint establishes admitted interpreter/stdlib/application
import roots before C02 or project parsing. It must ignore caller-controlled Python
paths/environment/user-site and disable unadmitted site hooks; a venv or `-I` alone
is not sufficient. No ambient `.pth`/sitecustomize/current-directory module can run
before policy. See [startup design](installation-architecture.md) for proposed
isolated/no-site bootstrap and future canary tests. This remains NOT_RUN and does
not protect a compromised OS/runtime or qualify ordinary unsafe dev invocations.

## Trusted and untrusted execution

Only original reviewed core and explicitly qualified runtime libraries may execute
inside the monolith. C04 and C08 never dynamically import user/community package
Python, JavaScript, native libraries or templates. All TOML/JSON/Markdown, tool
results, model output and remote metadata are untrusted data even when read-only.
Parsing does not run hooks, resolve network dependencies, expand shell variables or
open a referenced resource automatically. Bound bytes, nesting, record counts,
stream frames, decompression ratios, runtime and memory at each boundary.

Process-local grant objects are minted by policy after a validated request and
cannot be deserialized from external JSON. Revalidate exact action/config/package/
artifact scope immediately before use; changed identity invalidates approval.
Python object encapsulation is a coding discipline, not protection against trusted
code compromise or arbitrary code already loaded in the process. Stronger threat
requirements need a separate broker/OS boundary, not another Markdown rule.

For source access, resolve/open under declared roots using platform-qualified
no-follow/reparse-safe handles and verify the same opened bytes used for identity,
analysis and output. Detect drift before/after streaming; do not check a path and
later reopen it unchecked. Windows and Unix mechanisms differ. Missing safe path
semantics block the affected access/support claim. Tests must include case-folding,
Unicode, archive entries, hard links and concurrent swaps, not only `../` strings.

## OS backend strategy

MVP executes no untrusted extension or agent code. Its initial install/read-only
source operations still need platform path and storage qualification. Later Linux
candidates include namespaces/resource controls with a reviewed launcher; Windows
candidates include AppContainer/low-privilege brokering; macOS requires a separately
researched supported broker or isolated environment. None is presently selected or
qualified; native client sandbox evidence is limited to that client's actual scope.
A container name, Python subprocess, worktree or protocol is not confinement.
No fallback to unrestricted execution, root, relaxed policy or a shared secret-rich
environment is permitted to obtain a successful run. See the candidate sources and
access limits in [the evidence register](evidence-register.csv).

Native clients may start ambient MCP servers, hooks or executable resources outside
their usual command sandbox. C08/C02/C05 must preflight their exact effective config
and executable identities and admit the complete local process tree into an outer
qualified boundary. No automatic native trust import, broad environment inheritance
or global-config edit; unknown startup behavior blocks supervised launch. Client
sandbox flags and telemetry alone are not this whole-launch qualification.

## Privacy and release defaults

No telemetry egress, observer, schedule, model call, network listener or message
connector starts by default. Local evidence is minimized and redacted before
retention/export; sensitive raw artifacts require explicit scoped storage consent.
Deletion covers derived facts, snapshots, journals, backups and exports under
control, while disclosing forensic/external-copy limits. Same-user malware/root,
compromised OS/provider and arbitrary external client actions remain residual threats;
do not advertise protection against them from in-process policy alone.

A free MIT core cannot depend on restricted competitor code, paid inference, a
proprietary account or unclear redistributed artifacts. Exact code/runtime/build/
model/data/service rights and notices remain separate gates. Source/license and
security review are necessary even for an optional adapter. No existing BLOCKED
ECC isolation or unresolved rights gate is bypassed by this architecture.
