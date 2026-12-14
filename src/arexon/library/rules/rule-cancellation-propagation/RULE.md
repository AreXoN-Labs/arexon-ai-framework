---
name: rule-cancellation-propagation
description: "Propagate cancellation with honest partial-effect reporting."
license: MIT
---

# Propagate cancellation with honest partial-effect reporting.

## Activation

Apply when an operation supports cooperative cancellation or deadlines. Do not apply to assuming a timeout forcibly stops all underlying work. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify where the cancellation signal enters and which awaited or blocking dependencies can observe it. Do not claim enforced termination for an API that merely stops waiting for a result.

2. Perform necessary bounded cleanup, then preserve the cancellation outcome according to the existing interface. Restrict shielding or non-cancellable work to the specific finalization that cannot safely be abandoned.

3. Keep completed and uncertain effects attached to the operation identity. A cancelled caller must not automatically cause a fresh submission while an earlier external action may still finish.

4. Exercise cancellation before work, during a controlled wait and after an effect starts. Observe owned work completion separately from the wrapper returning, and report any dependency that cannot be cancelled honestly.

## Acceptance

- Cancellation reaches supported owned work and remains distinguishable from success.
- Unknown effects cannot trigger blind replay.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
