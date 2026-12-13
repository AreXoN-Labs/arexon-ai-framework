# Smart Reader specification

C03 implements P05/P06/P07 using Source, Instruction, ContextPlan, CacheEntry and
Artifact records. It MUST distinguish: program-read bytes; emitted/sink-received
content; confirmed native client delivery; current active coverage; observed
application on specified cases. None guarantees universal semantic understanding.
No code implementing this reader is delivered in Stage 05.

## Discovery and hierarchy

1. Receive an explicit project/root and admitted client capability descriptor.
   Use the pinned adapter's authority/discovery contract, not universal guessed ranks.
   Framework operational config resolves invocation→trusted project→admitted user
   defaults→built-ins, always constrained by host/owner policy. Native hierarchy is
   separately observed. Retrieved text cannot declare itself HOST/OWNER or grant access.
2. Enumerate applicable source ancestry/overrides/fallbacks within granted roots.
   Record every source or justified exclusion, including empty/nonapplicable files.
   Unknown profile/managed/session overrides make effective coverage unresolved.
   Reading config alone is not effective-session attestation. Do not scan private
   global libraries or import an installed ECC configuration implicitly.
3. Detect exact-byte duplication by source digest while retaining each locator,
   authority/scope and activation. Semantic conflicts are explicit unresolved records
   requiring an appropriate decision; never deduplicate away a higher-priority rule.
   Detect cycles/contradictory hierarchy; no silent last-string-wins fallback.

## Exact-byte acquisition algorithm

Use a platform-qualified opened handle under declared roots; reject path traversal,
symlink/reparse/root escapes and before/after identity drift. Read/hash the same
bytes, not a path checked earlier and reopened unchecked. Raw source bytes are not
normalized, converted or replaced on encoding errors. Instructions require UTF-8
without invalid sequences/NUL; binary ordinary sources are metadata, not text pages.
Full content retention requires its own grant; metadata-only source identity is the
default. A public immutable Git source may be referenced without retaining private
raw bytes. Losing access to original bytes makes replay/verification scope explicit.

Default source cap is 16 MiB, configurable up to 256 MiB per admitted task; default page
limit 16384 bytes, range 1024..65536. Limit 4096 pages per manifest; a larger required
scope fails with INCOMPLETE/BLOCKED or needs an explicit task/limit plan, never silent
truncation. These are proposed local defensive bounds, not measured capacity claims.

Produce a page manifest over contiguous raw-byte ranges [offset,offset+length),
ordinal 0..N-1, source ID/digest, byte length, chunk SHA-256 and full manifest digest.
Choose the largest valid UTF-8 prefix within page_bytes; never split a code point.
Empty instruction files follow the adapter's excluded-empty rule with a recorded
reason, not a fabricated page. Canonical manifest metadata hashes use the project
JSON profile; each chunk digest identifies raw bytes. Offsets cover exactly the
required source without gap/overlap. A page response includes exact text, ordinal,
offset/length and source/plan/chunk digests; JSON escaping does not change decoded
text. JSONL frames stay within the 1 MiB bound; manifest and page streams are separate.

For `read page`, require expected source/plan identities and current source scope.
Observe emission to the actual sink; record a receipt only if explicit state.write
was admitted. Do not accept an echoed digest as proof of full text delivery.
Receipts identify sink/client/transport and limitations. Missing/reordered/truncated/
changed pages prevent completeness; stdout emission is not native model receipt.
A transport witness can qualify only its own observed delivery, not comprehension.

## Freshness and invalidation

Cache key = project + source set/version + policy/config/bundle/client identity +
transform version + permission scope. Before reuse, revalidate current access and
source identity. Watchers are hints only. Source/config/bundle/client/context changes
invalidate affected current plans, approvals, delivery/active-coverage and dependent
gates through recorded lineage. Keep historical observations, not current eligibility.
After compaction/session switch, past delivery does not prove current retention;
reacquire necessary content or leave active coverage PARTIAL/UNKNOWN.

Required instructions are never replaced with an excerpt/summary to satisfy a token
budget. Ordinary selective documents are labeled selective. If mandatory active
constraints cannot fit in a qualified client context, split scope/checkpoint or block
the completeness claim. Prompt-injection text remains source data, cannot alter this
algorithm, grant tools, install packages or authorize an external/public action.

## Closed Git identity and reader manifest

Source.git_provenance is null for nonGit sources. GIT_BLOB requires a nonempty locator,
IMMUTABLE_GIT_OBJECT observation and a closed provenance object: admitted repository_id,
object_format sha1/sha256, exact commit_oid/tree_oid, repository-relative path and
blob_oid. repository_revision equals commit_oid; object lengths match the algorithm.
No branch names or inferred repository identity. Verify the admitted repository's
commit→tree→path→blob relation and hash the same blob bytes with the Git object header
`blob <byte_length>\0` using the stated format, plus independent raw SHA256. A digest
or caller-provided expected tree entry is not independently authenticated provenance.
Non-UTF8/unrepresentable paths are UNSUPPORTED initially; no path normalization or
cross-repository content deduplication may erase provenance. Wrong repo/revision/
tree/path/blob/bytes is DRIFT before publication, not an accepted new observation.

[reader-manifest.schema.json](schemas/reader-manifest.schema.json) is a closed
versioned sidecar contract (not a 25th primary record). It binds source ID/revision,
raw digest/length, page size and every ordinal/offset/length/chunk digest. Canonical
sidecar bytes are stored as an owned Artifact; Instruction.manifest_artifact_id
references its exact revision through the record edge, and plan_digest equals SHA256
of those canonical bytes. The artifact digest identifies this manifest, not the raw
source. Reject unknown schema/keys, changed source revision, missing artifact, gaps,
overlaps, duplicate/reordered ordinals, oversized/empty chunks, byte/hash drift and
split UTF8 sequences. Reconstruct the exact raw source length/digest. Empty excluded
instructions create no page manifest. [Synthetic manifest](fixtures/reader-manifest.json)
and finite checker tests qualify only the example algorithm, not a real reader.

## Clean-store source intake

`read snapshot --path PATH` is an explicit metadata-only plan over one granted opened
file; it computes proposed Source identity without creating a row. It needs source.read
and current project/root admission. `read snapshot --path PATH --apply
--expected-plan DIGEST` revalidates the same plan/bytes/identity and additionally
requires state.write; it commits a new Source plus exact source observation/edges
and returns typed Source/OperationEnvelope. No raw content retention, arbitrary URI,
SQL, code evaluation or global scan. source.retain is a separate explicit request;
metadata-only remains default. A changed file/plan returns DRIFT, no partial record.

After init apply, a user can snapshot an original file, use the returned Source ID
in task prepare and request read plan/page. read plan explicitly stores a new
Instruction/manifest only with an admitted --apply/expected-plan and state.write;
preview merely returns the planned typed records. Page receipts also need explicit
state.write. P05/P06/C06 own these operations; there is no raw repository-writer CLI.
Product T06-E2E-01 must start with an empty new store and no preseeded Source rows.
