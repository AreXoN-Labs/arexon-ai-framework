---
name: specialist-deployment-config-validation
description: "Validate the effective deployment configuration before a service starts with unintended behavior."
license: MIT
---

# Deployment Config Validation

## Activation
- Use when a deployed application combines defaults, files, environment and runtime overrides.
- Do not use for editing unrelated machine-wide settings or treating one file as the effective configuration.

## Procedure
1. List configuration layers and precedence for the actual launcher. Identify values controlling destinations, credentials references, storage ownership and feature activation, while keeping secret values out of the evidence.
2. Resolve a bounded effective configuration through the supported entry point where possible. Record unknown session or managed overrides instead of assuming that reading the main file proves no override exists.
3. Test missing required values, incompatible combinations, invalid types and source drift with synthetic inputs. Discovery should not activate hooks or external integrations, and configuration data must not acquire permissions through a self-declared trusted flag.
4. Compare the effective result with the intended deployment and record exact source/version identities. A change to a consequential source invalidates the prior applicability decision. Report unsupported launcher or platform paths rather than creating a parallel parser that silently disagrees with the real application.

## Acceptance
- Synthetic precedence and invalid-combination cases match the supported launcher's behavior.
- Unknown overrides or changed configuration sources cannot yield a false complete or activated result.

## Provenance
Pin manifests, runtime and tested environment with observed checks. Live infrastructure effects remain UNKNOWN unless actually qualified; design references are inventory metadata, not copied procedures or deployment guarantees.

Content status: CONTENT_CANDIDATE. Original MIT contribution, copyright AreXoN Labs.
