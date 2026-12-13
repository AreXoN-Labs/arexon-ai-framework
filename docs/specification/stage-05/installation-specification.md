# Installation and trusted startup specification

BP01 targets a local-built admitted pure-Python wheel, zero runtime Python dependencies
and a qualified absolute bootstrap invocation. This document does not install/build
anything or claim an available `arexon` binary. Beginner bundled runtimes and automatic
updates remain separately qualified later artifacts.

## Build and artifact contract

Select setuptools 84.2.1 build backend (build-time only), after exact artifact/source/
vendored-rights/security intake in a verified isolated build environment. The selected
PyPI metadata URL/digest in technology-versions.json identifies the candidate; no
upstream code was acquired/executed here. Use a fixed source revision, reviewed
pyproject metadata and explicit source allowlist; produce wheel METADATA/WHEEL/RECORD,
full owned-file digests, notices, interpreter/build backend identities and reproducible
inputs. Verify no private files, caches, credentials, hooks, global config or unexpected
entry points are included. Reject symlink/archive/path escapes and unowned collisions.
Do not hand-roll a new wheel standard or depend on a runtime SDK merely for packaging.

Developer install uses an explicit new owned environment and admitted wheel with
network/dependency resolution disabled. Existing Python, ECC, client config, shell
startup and projects remain untouched. Installation authority is the trusted operator/
installer outside the future app; bootstrap cannot retroactively authenticate itself.
Receipt stores exact interpreter/stdlib/native loader/bootstrap/package roots and
file identities. A source tree/editable install/ordinary console-script/`python -m`
from an arbitrary project is not the supported trusted-inspection entrypoint.

## Qualified entrypoint vector

Initial supported logical command `arexon ARGS` maps to the literal argument vector:

```text
[absolute_admitted_python, "-I", "-S", absolute_owned_arexon_bootstrap.py, ARGS...]
```

No shell is inserted. Trusted operator/build receipts supply these absolute values;
project content/env cannot select them. CPython 3.12/3.13/3.14 differ in venv prefix
initialization, so record executable/base-prefix/stdlib/pyvenv/embedded path settings,
not assume venv `sys.prefix` proves a private import root. `-I` removes Python
ambient paths/env but does not alone suppress all site startup; `-S`/equivalent
qualified embedded startup must prevent .pth/sitecustomize before policy.

Before importing app code, bootstrap checks admitted runtime/bootstrap identity and
expected default importer/stdlib/native-loader roots, then loads **only the owned
arexon package namespace** from its explicit __init__.py with a fixed package path
(e.g. stdlib importlib direct-file package specification). Do not append cwd or all
site-packages to sys.path, call site.main(), discover plugins or run project files.
The reviewed __init__ has no startup effects. Core services load only after this
boundary; C02 then performs normal project/action admission. A launcher convenience
wrapper/icon is advertised only after proving the identical argv/startup/loader policy
on that OS. This does not claim protection against a compromised OS/runtime or
same-user replacement of the trusted installation.

## Required BP01 evidence and lifecycle

Build/install/uninstall on the actual supported runtime/OS; resolve actual imported
module files; hostile cwd/PYTHONPATH json.py/sqlite3.py/sitecustomize/.pth fixtures
must not execute a canary; unknown/drifted bootstrap/loader settings block before
project reads. Runtime commands must work without sqlite3/client/model and create
no project/global state. Package/private input and unexpected extra code are rejected.
Only fixture tests in a qualified disposable environment may exercise hostile code.
Those native startup/installation tests are NOT_RUN until Stage 06.

Uninstall compares receipt ownership/digests and removes only unchanged owned files.
Preserve modified/unrelated files and show incomplete removal. Update/rollback needs
an immutable old/new plan, exact artifact/rights/trust chain and compatible data state;
no mutable git pull or automatic self-update. Binary rollback never downgrades project
schemas or undoes external effects. App-only BP01 lifecycle is an enabler, not full
UCF-038 / UCF-065 / UCF-066 qualification. Each OS/bundle/signature/key bootstrap remains a release
gate without blocking source implementation of the independent first core.
