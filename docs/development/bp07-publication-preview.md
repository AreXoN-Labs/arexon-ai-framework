# Publication preview and profile planning

The trusted host supplies the exact outgoing content and newly reachable
history to `arexon.policies.publication.preview_publication`. Each entry
identifies an opaque subject and the expected digest of its bytes. The preview
binds the inventory and the destination, rereads each subject and checks its
digest before scanning. The host declares both inventory views complete only
after enumerating their actual scope.

Findings record a category and the opaque subject digest. Candidate bytes and
matched strings stay outside the report. An interrupted scan, unavailable object
or changed content leaves the preview incomplete. A complete scan without
findings returns `REVIEW_REQUIRED` because pattern checks are finite. The
operator still inspects the exact outgoing change and history. Git inventory
acquisition and publication remain with the host.

`arexon.context.profiles.plan_profile` preserves mandatory instructions,
security checks, tests, agents and the separate independent-review requirement
across all four profiles. ECO and BALANCED select zero optional agents.
QUALITY and DEEP AUDIT can select up to one and two respectively, within the
capacity the host reports. The plan exposes a digest of the unchanged required
work. The host supplies the already qualified optional candidates in priority
order. Reading this plan consumes no execution reservation.

This source slice uses the existing finite privacy scanner and leaves usage
reconciliation to the established accounting interfaces. Native and billed
usage remain unavailable without an admitted observation.

## Review the real outgoing Git range

```sh
./arexon --app "$AREXON_APP" --project-root "$REPO_ROOT" publication-preview \
  --base "$BASE_OID" --head "$HEAD_OID" --destination "$DESTINATION_LABEL"
```

Run against the exact local checkout root and two immutable commit IDs, with a
complete local history and an ancestor as the base. The preview scans the binary
outgoing diff and newly reachable raw commits, trees and blobs, including files
that disappear before the final head. Results contain digests and finding types.
The explicit destination label is a scope reference. The tool does not verify a
remote ref, push, approve release, or infer trading/business sensitivity. An
incomplete or flagged result needs independent review of the affected view.
