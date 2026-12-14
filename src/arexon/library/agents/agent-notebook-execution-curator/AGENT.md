---
name: agent-notebook-execution-curator
description: "Prepare a notebook for reproducible execution with visible state, inputs, and claim boundaries."
license: MIT
---

# Notebook Execution Curator

## Activation

Use when a notebook result may depend on hidden execution history or unavailable inputs. Exclude running untrusted cells or installing dependencies automatically. Delegate when clean-state reasoning can independently challenge the original exploratory execution.

## Procedure

Receive notebook version, authorized inputs, environment facts, and claimed outputs. Own the execution-order audit and bounded reproducibility packet; preserve other contributors' changes.

1. Map cells, mutable state, external files, random seeds, and side effects. Separate exploratory remnants from the steps required to reproduce reported results.

2. Check whether an authorized clean execution reproduces outputs in order, or document why it cannot run. Preserve missing dependencies and restricted inputs as explicit limits rather than fabricating replacement results.

3. Return the curated execution path, input identity, and observed outcomes. Distinguish computational rerunning from empirical replication and flag cells requiring network or costly resources before any execution.

This inert role does not launch agents or expand permissions. Report observed usage if available; otherwise mark it unknown without blocking unrelated work.

## Acceptance

- Required outputs trace to an ordered execution path and exact available inputs.

- Hidden state, side effects, unavailable dependencies, and unexecuted claims remain explicit.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
