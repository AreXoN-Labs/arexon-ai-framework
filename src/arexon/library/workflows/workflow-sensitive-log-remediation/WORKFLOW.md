---
name: workflow-sensitive-log-remediation
description: "Remediate a bounded sensitive-data logging path and preserve diagnostic usefulness."
license: MIT
---

# Sensitive Log Remediation

## Activation

Use when synthetic or authorized evidence shows sensitive values entering diagnostics. Exclude collecting real secrets or deleting historical logs without authorization.

## Procedure

Blueprint for an authorized task; it does not start a runtime engine, launch agents, or grant external-action authority.

1. Map sensitive sources, derived values, exception formatting, destinations, and retention context. Preserve minimal evidence and do not reproduce confidential values in reports.

2. Choose redaction, omission, structured safe fields, or boundary redesign based on diagnostic need. Apply protection before emission rather than relying solely on downstream filtering.

3. Implement assigned changes and exercise normal, failure, debug, nested, and alternate representation cases with synthetic markers. Verify useful correlation and error context remain available.

4. Request independent review of leakage tests and covered paths. Historical exposure, third-party ingestion, credential rotation, and retention changes need their own evidence and authority.

5. Return the corrected boundary, observed tests, and residual destination risks. Do not claim complete absence of sensitive data from a finite pattern scan.

Reuse cached artifacts only when input identities, method, and relevant conditions still match; invalidate affected conclusions after changes. Record phase evidence in the existing task record.

## Acceptance

- Covered diagnostics exclude synthetic sensitive values while retaining necessary operational context.

- Historical and untested destinations remain distinct from the repaired emission path.

## Provenance

Original AreXoN Labs content under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Effectiveness, runtime execution, and platform qualification remain separate evidence.
