# Development and acceptance workflow

## Contribution path

1. Inspect current instructions, Git state, open PRs, roadmap and checkpoint.
2. State the authorized scope, prerequisites, intended evidence and stop gate.
3. Create a topic branch. Keep `main` intact and preserve unrelated edits.
4. Make a focused change using the existing templates and workflows.
5. Validate locally where supported; record unavailable checks explicitly.
6. Obtain independent review of the diff and requirements. Record reviewer type,
   reviewed revision, findings, resolutions and remaining limits. An AI review is
   not a human GitHub approval and cannot be submitted as self-approval.
7. Review outgoing content and history for public suitability, then push and open
   or update a PR using the existing pull request template.
8. Inspect actual check names and results, mergeability, effective rules and base
   freshness. A local success does not replace GitHub's required checks.
9. Recheck the exact head against the current base and merge eligible PRs through
   the protected GitHub flow. Record the merged revision and final checks.
10. Publish the stage report. Obtain separate owner approval for an official Release.

Do not disable protection, use an admin bypass, force-push protected history,
enable auto-merge or test destructive actions on `main`. A ruleset can protect a
branch even when the legacy branch-protection endpoint returns 404. Read the
effective branch rules as well as repository rulesets.

## Keep public documentation and evidence current

Update the English user and technical documentation with behavior changes.
Keep the [Lite entry guide](../user-guide/lite-start-here.md) useful for a new
user. Check installation, update, rollback, removal, first launch, optional
support, project recovery and current platform limits against the exact
documented version. Distinguish source implementation, local or hosted
verification and published artifacts.

Before publication, inspect outgoing files, examples, tests, CI artifacts and
the history the branch makes public. Use synthetic projects, neutral paths
and references to sanitized evidence. Keep real project names, registries,
profiles, memory, conversation history, session logs, private endpoints,
credentials, machine-specific launchers, dashboard exports and screenshots
out of public material. CI artifacts need the same check as committed files.
If historical material contains sensitive information, follow the private
reporting route and obtain authorization before rewriting history.

## Verify commit identities at each protected merge

Before merging, fetch the exact current base and reviewed head, run
`python3 tools/check_delivery_privacy.py --commits "$BASE" "$HEAD"`, and
require the named GitHub checks and independent review. Resolve the approved
account's GitHub noreply address before merging. The standard
`ID+LOGIN@users.noreply.github.com` address must match the authenticated
account reported by `gh api user`. Keep that address in a shell variable
and never print an alternative private address.

Pass the approved address explicitly to the protected GitHub operation:

```sh
gh pr merge "$PR" --merge --match-head-commit "$HEAD" --author-email "$APPROVED_NOREPLY"
```

Fetch the merge SHA from `gh pr view "$PR" --json mergeCommit` after the
merge. Run both checks against the server-created object:

```sh
python3 tools/check_delivery_privacy.py --commits "$BASE" "$MERGE" \
  --merge-author "$MERGE" "$APPROVED_NOREPLY"
```

The required PR job scans both identities and trailers of incoming commits.
The security job also checks the actual published range on each main push.
If a local or hosted audit fails, stop downstream publication and report the
affected commit and field privately. Changing an address setting only
affects later commits. Do not rewrite history as part of this procedure.

## Run foundation checks

Use GitHub's PR checks for the authoritative three-job result. To run the existing
Python assertions locally without maintaining a duplicate suite, use the same
embedded workflow payloads (Python 3.11+; PyYAML 6.0.2 is needed only for repository
validation). Do not install host packages implicitly when a dependency is absent.

```bash
python3 - <<'PY'
from pathlib import Path
from textwrap import dedent
for name in ("documentation", "security"):
    source = Path(f".github/workflows/{name}.yml").read_text()
    payload = dedent(source.split("python3 - <<'PYCODE'\n", 1)[1]
                    .split("          PYCODE", 1)[0])
    exec(compile(payload, f"{name} workflow payload", "exec"), {})
PY
```

This executes the assertions, not a local simulation of the GitHub runner or
ruleset. YAML parsing/template syntax remains covered by the repository-validation
job; local execution of that payload is NOT_RUN if PyYAML is absent. Run
`git diff --check` and inspect relative documentation links for documentation
changes. Scan staged/tracked content plus newly reachable commits before a push;
review binary assets and recognize pattern-scan limits.

## Run the retained macOS SM-01 regression

Run the offline regression with the retained interpreter and explicit input
paths. Use an admitted isolated daily-local installation, its exact wheel, a
separate admitted previous installation, an inert BP05 fixture directory
containing `request.json` and `source/`, and an existing writable scratch parent
with room for the owned runtime-copy and lifecycle fixtures.

```sh
"$RETAINED_PYTHON" -I -S -B tools/test_local.py \
  --app "$ISOLATED_CURRENT_APP" --wheel "$CURRENT_WHEEL" \
  --previous-app "$ISOLATED_PREVIOUS_APP" \
  --workflow-fixture "$INERT_BP05_FIXTURE" --temp-root "$REGRESSION_SCRATCH"
```

The runner separates reviewed source tests, admitted BP02–BP04 operators,
installed-client tests, and previous-to-current lifecycle tests. Fresh
interpreters prevent source fixtures from changing a later C09 process.
`--temp-root` supplies the scratch parent for package tests that accept it.
Some existing tests create their own temporary subdirectories under the native
temporary root. Pass `--python-source` with the pinned archive to include the
optional rebuild boundary test. The runner lists the historical 654-entry suite
as NOT_RUN because it requires the matching source manifest. The nine
historical passes are retained in the [native-library evidence](../reports/native-library.md).
Current 840-entry checks require their own exact artifact. OS-specific and
asset-dependent skips retain their reasons.
Use the existing per-package
qualification tools for formal package receipts and independent platform claims.

## Safe GitHub qualification

Use a topic PR and existing CI only. Record each probe's head/base SHA and URLs.
To test strict freshness without writing to `main`, branch from a known older
ancestor, pass required CI, and inspect GitHub's `BEHIND` merge state. Incorporate
the current `main` into the topic branch afterwards.

For a negative CI probe, temporarily omit a required public fixture such as the
banner only on the topic branch. Record the expected failed job and GitHub's
`BLOCKED` state after the branch is current. Restore the fixture byte-for-byte,
then run CI on the final proposal. Make the intentional failure clear in the PR.
Never use a real secret or malicious payload to exercise a public scanner.

Read-only mergeability evidence together with active rules and actual failing
checks qualifies the observed gate state. Do not invoke a merge mutation as a
"dry run": it could merge. State explicitly that a server-side merge rejection
was not attempted. Protection against deletion/force-push is configuration
evidence; do not claim a destructive live probe.

## Stage exit requirements

Every completed stage needs:

- Source changes if applicable; technical documentation and a user-facing guide.
- Appropriate tests, results with traceable evidence and known limitations.
- Dependency/license and publication checks for affected material.
- Changelog and roadmap updates, a PR, final-revision CI and independent review.
- A checkpoint with remaining work and unresolved qualification criteria.
- A public documentation update on `main` for every verified stage, covering the
  README, changelog, roadmap, technical and user guides, and the applicable
  capability and qualification records. Update these in the stage PR or a
  coordinated documentation PR. Distinguish source on `main`, published releases,
  and local installations. Cite the tested revisions and limits.
- Merge completed, verified work after the required checks, independent review,
  and security and publication review. This synchronization needs no separate
  owner sign-off. An official Release always needs separate owner approval.

Use `PASS`, `PARTIAL`, `FAIL`, `BLOCKED` and `NOT_RUN` with a precise scope.
Missing mandatory evidence prevents an overall stage PASS. Explicitly explain
nonapplicable source/runtime tests for a documentation-only stage.

Stage 00 is a foundation proposal, not runtime implementation. Stop after the
qualification report and owner review. Stage 01 requires a subsequent instruction.

## Product capability progress (from BP04)

After every implementation package, update the87 original planned IDs in
[the progress register](../reports/capability-progress.csv). Keep implementation
status separate from functional qualification. Preserve phase assignments and
unresolved evidence; tests, contracts, components and aliases add no product rows.
BP01 closes no UCF; candidate package closure still needs the original acceptance
criteria and the approved integrated qualification gate.

Run `python3 -B tools/check_capability_progress.py --write` after an intentional
CSV update, inspect the diff, then run it without `--write` to validate all counts,
percentages and derived documents. An independent review must assess semantic
status/evidence changes; structural validation does not certify implementation.
Report counts and percentages for all six statuses overall and for Foundation,
MVP, Alpha, Beta, RC, Stable and Future in every package report.

Maintain four distinct axes in the same87-ID register: implementation, functional
qualification, per-platform qualification and ECC parity. Derive ECC associations
from the existing1644-entry ledger without treating many-to-many links as product
features. Native SQLite helper experiments do not qualify public product flows or
the Windows safe filesystem backend. Preserve exact evidence scope and required
skips independently from green job outcomes.
