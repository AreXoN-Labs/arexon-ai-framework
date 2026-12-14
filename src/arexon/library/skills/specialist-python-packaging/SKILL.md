---
name: specialist-python-packaging
description: "Verify Python package contents and imports. Use when a Python project changes package layout, entry points or wheel contents."
license: MIT
---

# Verify Python package contents and imports

## Activation

Use when a Python project changes package layout, entry points or wheel contents. Do not use for rebuilding interpreters or replacing the project dependency manager.

## Procedure

1. Inspect the current build backend, source layout and declared distribution metadata. Identify import names separately from the distribution name and preserve supported interpreter constraints.

2. List the expected wheel modules, non-code resources and entry points before building. Ensure package data uses an installed-resource API rather than assumptions about the repository working directory.

3. Build through the existing approved backend in the permitted environment. Inspect the archive for missing resources, accidental tests, credentials, local caches and unintended dependency metadata.

4. Exercise the supported entry point from outside the source directory using an isolated installed candidate when authorized. Distinguish archive inspection, source imports and real installation evidence.

## Variant and failure path

Namespace packages and editable installs can conceal missing files that a wheel needs. Include at least one resource read and import from the final archive or installed artifact, not only editable development.

## Acceptance

- Archive contents and metadata match an explicit expected distribution set.
- Installation or its precise unavailable prerequisite is recorded without silently falling back to repository imports.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
