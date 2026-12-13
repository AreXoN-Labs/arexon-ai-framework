# Data architecture

Proposal: project-local **SQLite repositories plus owned content-addressed artifacts**,
with strict versioned JSON interchange and read-only human TOML configuration.
See ADRs 003/004/010/016/017. No SQL schema, executable migration or production
storage implementation is shipped in this stage.

## Identity and record classes

Every record has schema version, project ID, stable record/operation ID, observation
scope, source/config identities, timestamps and explicit status/limitations. Names
and paths are display/locator data, not sufficient authority. Canonicalization rules
must be specified in Stage 05: raw-content identity is distinct from normalized
JSON identity. Reject duplicate JSON keys, non-finite numeric values, ambiguous
Unicode/path forms, unknown mandatory fields and excessive size/depth; bounded
parsers do not evaluate tags, templates, expressions or embedded commands.

| Record class | Logical owner / required boundary |
| --- | --- |
| Project/root references | C01; explicit trusted root handle and approved state location, not an automatic scan of all projects |
| Task/decision/operation | C05; accepted scope, owned effects, prerequisite and revision history |
| Source/context manifest | C03; exact source revision/digest, locators, scope, hierarchy, delivery and transformation lineage |
| Package/trust/rights | C04/C02; immutable bundle identity, compatibility, license/notices and separate activation grants |
| Evidence/verification/review | C07; requirement/artifact links, observer/reviewer identity and freshness, not only a signed claim |
| Session/knowledge/checkpoint | C06; transcript distinct from derived facts and execution state; scoped provenance/retention |
| Usage/export metadata | C07; counter provenance, subset/aggregation semantics, pricing version and redacted payload policy |

A small local registry contains opaque project IDs, aliases and state-location
references only; content stays in separate project stores. Public exports omit
personal paths, sensitive labels, raw instruction contents and credentials by default.
Switching a project never transfers its knowledge, approvals or grants implicitly.

## Persistence and concurrency

Use explicit SQLite transactions, foreign-key checks, expected-generation compare-
and-swap, bounded busy waits and operation ownership fences. Initial proposal uses
rollback journaling and FULL synchronization on a qualified local filesystem,
without a permanently running server. Check actual SQLite version/compile options
and read back critical PRAGMAs: an unknown PRAGMA may be silently ignored
([SQLite reference](https://www.sqlite.org/pragma.html)). WAL is a later measured
option, not a way to enable network/shared-cloud storage. One writer remains a
limit even with WAL ([WAL documentation](https://www.sqlite.org/wal.html)).

Never place the live database on NFS, network shares or unqualified cloud-sync/
placeholder storage. File locking and synchronization behavior are prerequisites,
not inferred from a path suffix. Doctor reports uncertain storage capability and
blocks a durability claim or unsafe write mode. Bounded transactions avoid holding
a lock while a model, human approval or external process is running. Read-only
queries and rejected operations must not silently migrate or initialize state.

## Artifact publication and versioning

Large owned artifacts are outside database rows; the database stores identity,
length, ownership, retention and references. Publish temporary bytes, synchronize,
atomically rename within the same filesystem and synchronize the directory where
supported, then commit the database reference/generation. The database and filesystem
are **not one atomic transaction**. Before a reference is eligible for use, validate
artifact existence/digest and generation completeness. The [recovery protocol](memory-recovery.md)
defines orphan, missing-artifact, concurrent-owner and interrupted-commit cases.
No append-only format or hash chain may bypass retention/deletion obligations.

Use explicit versioned migration plans with original preservation and schema/runtime
compatibility checks. Unknown or newer versions open for safe diagnosis only;
never rewrite them as an older schema. Install rollback does not automatically
roll back project data or completed external effects. Encryption, multi-device
sync, vector stores and graphs remain separately admitted future extensions.
