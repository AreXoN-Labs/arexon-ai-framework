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
