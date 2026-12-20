# Local assisted MVP quick start

Use this candidate only for trusted own code on macOS arm64 with the retained
Python3.14.11. Keep current Codex/macOS permissions. No extra sandbox, VM, service
or model API is required. This is assisted local use, not public release approval.

1. Build/test the explicit `bp05` payload with `trusted-local-macos-v1` and the
   retained pinned backend. Verify the exact candidate wheel SHA, RECORD and C09
   receipt; version0.1.0a4 alone does not identify it.
2. Install into a new owned directory. Keep the reference installation. Choose an
   absolute source root and a separate state directory outside that root, beneath
   an existing owned0700parent. Grant only the exact relative instruction paths.
3. Prepare the typed Task/AcceptancePlan/catalog request. Use the reviewed
   `tools/workflow.py` operator to request `catalog`; the current task model supplies
   a SCOPE_BASED proposal bound to its snapshot digest. Proposals grant no access.
4. Request `context plan --input -`. Inspect task/context views, then `read page`
   for every ordinal using the instruction's exact manifest pin. A matching hash
   alone does not establish a complete read or instruction use.
5. Add `--persist-metadata` only when storing Source/acceptance-Artifact/Task
   metadata is intended. Original instruction bodies are not stored. Tasks remain
   PLANNED; acceptance checks and completion are separate.
6. Inspect operation timings, context size and cache counters. Separate CLI
   invocations revalidate FILE and rebuild their in-memory preparation. Missing
   native token counts remain UNAVAILABLE; bytes are not tokens.
7. On drift or a denied operation, stop and inspect the stated scope. A failed
   multi-record operation can leave confirmed partial metadata. Never widen
   permissions or use another executor to retry a platform refusal.

Uninstall through the existing lifecycle tool; modified/unowned files are preserved.
Rollback selects the retained unchanged reference. See [the operator guide](macos-pilot.md)
for exact command vectors and request shape. Formal selector quality, other-platform
support, public distribution and the matched Codex/ECC/AreXoN comparison remain
separate qualification scopes. Role guidance does not execute an agent.
