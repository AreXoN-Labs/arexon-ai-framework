# Data schemas and strict wire profile

The normative proposal is [contracts.schema.json](schemas/contracts.schema.json)
(24 record types) and [ports.schema.json](schemas/ports.schema.json) (22 typed request
types), JSON Schema 2020-12 under [the frozen keyword profile](schemas/schema-profile.json).
The local specification oracle implements only that explicit subset; it is not a
full standards engine or future product validation. Unknown keywords/references
fail closed; no network schema fetching or arbitrary executable validation occurs.

## Ingress, identity and limits

- Decode strict UTF-8, no BOM, no invalid/lone surrogate, duplicate object key,
  NaN/Infinity, float/exponent numeric token or trailing extra JSON document.
- Integers are exact and bounded to ±9,007,199,254,740,991; counters/revisions have
  tighter nonnegative schema bounds. `bool` is not an integer. Decimal monetary
  results use integer micro-units and a currency/pricing source, not binary floats.
- One record/frame is at most 1,048,576 bytes; maximum nesting 64. JSONL has exactly
  one complete record per LF line, escaped embedded newlines, bounded frames and
  explicit interrupted/trailing-frame failure. Never truncate into a success.
- Closed required fields: unknown version/type/key is INVALID_INPUT/UNSUPPORTED.
  Unknown values use a permitted null plus qualification/diagnostic, not empty string
  or zero. No coercion of strings to numbers, booleans or paths at ingress.
- UTC timestamps are canonical `YYYY-MM-DDTHH:MM:SS.ffffffZ`, calendar-validated;
  leap-second/ambiguous/local-time inputs reject. IDs use typed lowercase prefixes
  and 32 lowercase hex characters; identifiers carry no authority.
- AreXoN canonical JSON v1 sorts keys by Unicode code point, compact separators,
  UTF-8 without ASCII escaping, no floats and no Unicode normalization. It is **not
  RFC8785/JCS**. Hash exactly these canonical record bytes; raw source/artifact
  digests separately identify original bytes. No record includes its own digest.

Schema validation is followed by domain, project/reference, actor/permission,
freshness and operation-state checks. A schema-valid Permission/Verification/
InstallReceipt/BudgetReservation is still untrusted data, not a grant or admission.
SQL STRICT may coerce values; application strict JSON must run before SQL binding.

## Domain rules beyond schema

Project record ID equals project_id. Every persisted project record matches the
store's registered logical project and current trusted scope. Session/history,
checkpoint and effect restoration have distinct eligibility. Instructions require
contiguous ordered page coverage and observed authority/delivery axes; unresolved
native scope never becomes active completeness. Bundle resource paths are relative
portable ASCII components without empty/dot/dotdot, absolute/drive/backslash, symlink
or reparse escape; exact pinned dependency records only, no range solver in v1.
Cycles/duplicate IDs and conflicting same-ID payloads are explicit errors.

Unknown token telemetry has null counters/cost. ESTIMATE never fills native counter
fields; native/estimated fields and cache/reasoning subset semantics remain separate.
Hard spend reservation requires qualified usage/price enforcement, otherwise BLOCKED.
A reviewer label cannot establish independence: admitted assurance and distinct actor
scope are checked outside JSON. Imported task/evidence/eligibility states are claims.

Returned envelopes contain bounded typed records, diagnostics, optional page and
cursor; no open generic payload object. `data_digest`, when present, hashes canonical
`{records,page,next_cursor}` only, avoiding self-reference. Cursors are data bound to
project/query/source revision, never permissions. Pagination cannot hide omitted
mandatory evidence. The positive [24 examples](fixtures/valid-records.json) are
synthetic shape examples, not actual execution/telemetry or authenticated approvals.

Two closed sidecar contracts specify ReaderManifest and AcceptancePlan; they are owned Artifact payload formats, distinct from the 24 primary records and 22 port requests. Their exact schema/fixtures are validated with the same frozen profile.
