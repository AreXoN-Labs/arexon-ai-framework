---
name: specialist-disaster-recovery-rto-rpo
description: "Evaluate end-to-end recovery objectives across data, identity, configuration and service dependencies."
license: MIT
---

# Disaster Recovery Rto Rpo

## Activation
- Use when an owned service needs a scoped recovery readiness assessment or drill.
- Do not use for claiming readiness from a database backup or restart alone.

## Procedure
1. Define the failure scenario, required user journey and declared recovery-time/data-loss objectives. Identify critical data, configuration, identity references, runtime artifacts and dependent services needed to restore that journey.
2. Map the actual recovery sequence and ownership. Distinguish locally restorable state from external effects or services outside the project's control, and avoid assuming that an old credential or mutable image tag remains usable.
3. Rehearse the permitted scenario in an approved owned environment, preserving a working reference and user data. Measure elapsed stages and the actual recoverable data boundary; a running process is not enough if essential application validation is missing.
4. Compare observations with the objectives and record blocked prerequisites, manual steps and remaining risk. Do not turn an estimate or a partial component drill into a measured end-to-end claim. If a necessary environment is unavailable, deliver a concrete executable plan and label the unexecuted recovery scope honestly.

## Acceptance
- The drill verifies the required user journey and identifies the actual recovered data boundary.
- Reported recovery time/data loss distinguish measurement, assumptions and unresolved external dependencies.

## Provenance
Pin workload, service and test versions with actual observed outcomes. Untested incidents and production behavior remain UNKNOWN; design references identify existing inventory metadata, not copied procedures or empirical guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
