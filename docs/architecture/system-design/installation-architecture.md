# Installation and distribution architecture

C09 proposes explicit per-user delivery, ownership receipts, read-only diagnosis
and later guarded updates (ADRs 005/016/018). No installer, runtime package, signing
key, artifact or release is produced or executed in Stage 04.

## Initial and beginner delivery

The first developer artifact is a verified wheel for an isolated Python environment
with the declared CPython/SQLite prerequisites. No Node, Rust compiler, database
server, paid provider or external agent client is necessary for the offline slice.
A clean first-use guide must show a useful source/task/evidence workflow before
asking for model access. Missing prerequisites are diagnosed without silently
installing them or changing the system Python, shell startup or global AI config.

For beginners, propose later per-OS archives with a bundled reviewed CPython runtime,
local launcher, notices and uninstall receipt; no separately installed Python should
then be required. This is a separate qualification target, not a property of the
wheel or of the architecture stage. Evaluate PyInstaller's exact build chain and
bundled libraries against Go/native delivery before committing. Artifact signing,
trust bootstrap, OS prompts/notarization and dependency redistribution need real
source/artifact/license evidence; a digest alone proves integrity, not publisher
identity. No subscription or paid service is a runtime prerequisite for free core.

Candidate clean-environment targets: macOS on Apple silicon, Windows x64 and Linux
x64 on one explicitly pinned supported OS image each. Exact OS minima/images and
additional architectures follow Stage 05 intake; each is NOT_RUN until tested.
No support claim follows from a compiler's target list or documentation.

## Trusted startup before application policy

An isolated virtual environment is not sufficient startup isolation. Normal Python
module/script invocation can add caller-controlled import paths, and site startup
can execute `.pth`/`sitecustomize` code before C02 exists. See [CPython command-line
semantics](https://docs.python.org/3.14/using/cmdline.html) and [site hooks](https://docs.python.org/3.14/library/site.html)
(E04-036/037). The qualified app entrypoint must start the admitted interpreter
without caller `PYTHONPATH`/`PYTHONHOME`, current/project directories, user-site or
unreviewed site startup, before importing application or ordinary modules.

A candidate stdlib-first bootstrap uses CPython isolated/no-site startup (`-I`
and `-S`, or an equivalent qualified embedded configuration), then exposes only
admitted runtime/stdlib and exact owned application roots. `-I` alone is not proof
that all site hooks are disabled. Do not run/import `site`, process `.pth`, evaluate
sitecustomize/usercustomize or add ambient site directories to locate the app.
The application bootstrap and import-root configuration belong to the immutable
reviewed delivery artifact; dependencies, native loader paths and runtime options
need exact per-artifact qualification. No implicit shell/login startup or expansion
of a project `.env` is part of the launcher. OS/runtime compromise remains a residual
threat; application policy cannot retroactively protect its own startup.

A developer wheel is a distribution container, not proof that its conventional
console-script or `python -m` invocation is safe. Unqualified source-tree, editable,
ambient interpreter and unsafe developer invocations are unsupported for trusted
project inspection; later developer workflows need their own declared environment.
If the qualified entrypoint cannot establish this startup boundary, fail before
reading project content. No bootstrap is implemented or installed in Stage04.

Future clean-launch fixtures place synthetic hostile `json.py`, `sqlite3.py`,
`sitecustomize.py` and `.pth` canaries in project/current-directory, PYTHONPATH and
unadmitted site locations. A read-only core command must not execute them or change
its admitted imports; missing/drifted bootstrap/runtime identities must block launch.
Tests run only in qualified disposable environments, never against the host setup.

## Ownership-aware lifecycle

Plan → verify source/artifact/release identity → inspect grants/rights → explicit
apply → receipt. Keep application binaries/config overlays/project state distinct.
Record owned paths, previous/new digests, version, notices and transaction outcome.
Reject existing-file collisions/drift and symlink/reparse/root escapes; preserve
unrelated files. Download, trust, install and activate are separate actions. Do not
start a model, hook, observer, registry lookup, scheduler or server during install.

Updates are immutable versioned plans, not `git pull` of a mutable branch. Future
release metadata needs a qualified trust anchor/signature and anti-rollback policy,
with explicit key rotation/revocation. Until that is implemented/qualified, no
automatic updater or publisher-authenticity claim exists. Uninstall removes only
owned unchanged files and offers a separately scoped state-retention decision.
Application rollback does not downgrade project schemas or undo external effects;
those require their own compatible migration/reconciliation evidence.

The minimal MVP delivery enabler installs/removes only the app artifact and produces
basic diagnostics/version output. It does **not** implement full UCF-038/063/065/066,
auto-repair, package activation, upgrades or cross-platform lifecycle parity. All
broader Alpha/Beta lifecycle contracts retain their accepted cohort and NOT_RUN.
