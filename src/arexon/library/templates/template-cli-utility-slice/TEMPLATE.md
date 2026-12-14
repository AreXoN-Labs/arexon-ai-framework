---
name: template-cli-utility-slice
description: "Specify a command-line utility starter with stable streams, exit behavior, and bounded effects."
license: MIT
---

# Cli Utility Slice

## Activation

Use when a concrete local utility needs an implementation planning record. Exclude running generated commands or installing a command globally.

## Procedure

Instantiate this schema as a task-local planning record; reading it creates nothing. Preserve unresolved fields as unknown and reuse existing project mechanisms.

- inputs: {task: text, invocation_examples: list, platform_scope: list, permitted_paths: list, input_size: limit, existing_cli_conventions: text}.

- outputs: {command_shape: argv_schema, stdout: format, stderr: diagnostic_policy, exit_codes: map, owned_paths: list, help_examples: list}.

- qualification: {success: observation, malformed_argv: observation, missing_input: observation, interrupted_effect: observation, resources: limits, migration: old_invocation_mapping}.

1. Define parsing, validation, execution, and output boundaries independently so error reporting cannot masquerade as successful machine-readable data.

2. Choose a dry or planning mode only if it represents actual supported behavior. Record partial writes and cleanup requirements; documentation alone cannot provide rollback.

## Acceptance

- Invocation, output streams, exit codes, and effects are unambiguous.

- Acceptance covers invalid inputs and interruption with platform limits stated.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
