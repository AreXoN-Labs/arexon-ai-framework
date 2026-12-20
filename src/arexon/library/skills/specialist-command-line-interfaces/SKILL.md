---
name: specialist-command-line-interfaces
description: "Build predictable command-line argument and output contracts. Use when an application CLI changes commands, options, streams or exit behavior."
license: MIT
---

# Build predictable command-line argument and output contracts

## Activation

Use when an application CLI changes commands, options, streams or exit behavior. Do not use for adding shell integration or changing user shell configuration as a side effect.

## Procedure

1. Identify interactive and automation callers and define required arguments, defaults and precedence. Preserve a clear distinction between an omitted option and an explicitly supplied empty or false value.

2. Use the existing argument parser and keep machine-readable results on the documented output stream. Send diagnostics separately so callers can parse success output without filtering human prose.

3. Map command outcomes to exit status based on actual completion. Missing required work, partial effects and cancelled operations must remain observable instead of always returning zero after printing a warning.

4. Run actual subprocess tests for success, invalid input and operation failure. Include paths with spaces and a broken downstream output consumer when the CLI supports piping results.

## Variant and failure path

Shell quoting examples do not define the process argument array. Test direct argument invocation and document any intentional shell expansion rather than passing untrusted input through a command string.

## Acceptance

- Subprocess checks verify exit codes and separate output streams for each supported outcome.
- Argument parsing preserves explicit values and does not invoke unrelated tools or side effects on help or validation failure.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
