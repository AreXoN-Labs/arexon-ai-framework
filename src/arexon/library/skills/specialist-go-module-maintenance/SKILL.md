---
name: specialist-go-module-maintenance
description: "Preserve Go module and import compatibility. Use when Go changes module paths, dependency versions or multi-module workspaces."
license: MIT
---

# Preserve Go module and import compatibility

## Activation

Use when Go changes module paths, dependency versions or multi-module workspaces. Do not use for updating every dependency or generating vendored trees without a scoped need.

## Procedure

1. Identify the module path, supported Go version and active workspace configuration. Distinguish a local replace directive from a dependency that downstream users can actually resolve.

2. Trace changed imports through public packages and versioned module paths. Preserve semantic import versioning and inspect whether internal package boundaries are crossed by the proposed layout.

3. Use the repository dependency commands to produce attributable manifest and checksum changes. Check whether tidy or workspace settings hide an undeclared requirement in a separately consumed module.

4. Run affected package tests outside any accidental workspace replacement when the approved environment supports it. Inspect build tags and platform-specific files relevant to the advertised support scope.

## Variant and failure path

A go.work file can make a broken released dependency appear available locally. Verify the intended module boundary independently rather than treating workspace compilation as distribution qualification.

## Acceptance

- Manifest and checksum changes correspond to the intended dependency or layout update.
- The supported module boundary resolves without undocumented local replacements; unavailable external verification is reported.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
