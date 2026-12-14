---
name: rule-serialization-version-boundary
description: "Interpret persisted or exchanged data under an explicit version contract."
license: MIT
---

# Interpret persisted or exchanged data under an explicit version contract.

## Activation

Apply when serialized data outlives one implementation revision. Do not apply to adding a version field to every private temporary object without need. Project, user and platform instructions retain priority. This guidance adds no global gate, hook or execution permission.

## Procedure

1. Identify supported producer, reader and stored-data versions. Define whether compatibility requires reading old records, writing for old consumers or preserving unknown fields through a later write.

2. Give required missing information an explicit error or documented migration. A convenient zero or empty collection must not silently manufacture an observation that the earlier record never contained.

3. Keep migration steps bounded and attributable to an input version. Reject unsupported future variants when they cannot be interpreted safely rather than relabeling them as the current complete structure.

4. Test an oldest supported record, a current record and a future or malformed one through the real parser. Include read-modify-write where unknown-field preservation is part of the promised behavior.

## Acceptance

- Supported versions retain their defined meaning after parsing or migration.
- Unsupported records remain distinguishable from complete current data.

## Provenance

Original MIT guidance, copyright AreXoN Labs. No upstream or private instructions copied. Content status: CONTENT_CANDIDATE. Application and practical effectiveness require separate task evidence.
