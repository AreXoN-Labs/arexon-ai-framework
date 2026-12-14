---
name: rule-python-relative-path-owner
description: "Resolve Python resources from their declared owner, not incidental cwd."
license: MIT
---

# Resolve Python resources from their declared owner, not incidental cwd.

## Activation

Apply when a module reads a package resource or project-relative file. Exclude changing the process working directory as a hidden fix.

## Execution

Choose a package-resource API for installed data and an explicit caller root for project data. Avoid deriving all resources from the current working directory, which can differ between a CLI, test runner and installed client. Preserve host path admission separately.

## Verification

Run the affected public entry from another owned working directory and check that it reads the intended resource without broad fallback searches.

## Boundaries

Apply only to the touched behavior. Current user, project and platform requirements retain priority; this rule grants no permissions and introduces no unrelated approval or execution gate.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instruction text copied. Content status: CONTENT_CANDIDATE; practical effectiveness requires task evidence.
