---
name: rule-dependency-change-scope
description: "Keep dependency changes attributable to a concrete need."
license: MIT
---

# Keep dependency changes attributable to a concrete need.

## Activation

Apply when a requested change adds or updates an external component. Do not apply to upgrading the entire environment to repair one unrelated behavior. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify the capability the existing components cannot supply and inspect the project's established dependency mechanism. Prefer a supported current facility when it already satisfies the observable requirement.

2. Record the proposed component's exact source, version and license evidence at the change boundary. Keep build, test and shipped runtime scopes separate rather than assuming every local package will be redistributed.

3. Inspect transitive and lockfile changes for unexplained additions. Do not install tools, alter system package managers or activate integrations merely because a guidance document mentions them.

4. Run appropriate compatibility checks in the available approved environment and report unavailable ones. Preserve the existing working runtime unless the change has an evidenced technical dependency on replacing it.

## Acceptance

- Each introduced component has a specific purpose and attributable version change.
- Unrelated environment upgrades and unsupported rights claims are excluded.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
