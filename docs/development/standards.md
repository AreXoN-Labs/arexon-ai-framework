# Engineering standards

## Architecture and implementation

- Research existing mechanisms before adding another abstraction or dependency.
- Keep modules cohesive, interfaces explicit, and adapters separate from core
  policy. Language and package choices remain open until the approved design.
- Record consequential choices in architecture decision records with alternatives,
  constraints, compatibility effects and verification criteria.
- Validate external inputs at trust boundaries. Use deterministic error handling,
  bounded execution, cancellation and documented recovery where applicable.
- Keep configuration separate from credentials; use portable paths and synthetic
  fixtures. Do not couple the public framework to a private installation.
- Specify idempotency before retrying operations with side effects. Preserve
  compatibility or document breaking changes and migrations.

## Security and dependencies

Apply least privilege and the repository security policy throughout development.
Untrusted skills, hooks, MCP responses and model output cannot grant permissions.
Do not silently enable executable extensions or relax sandbox and approval rules.
Use explicit permissions and immutable revisions for CI actions; keep checkout
credentials disabled unless a justified workflow requires them.

Before adding or updating a dependency, record its purpose, source, pinned version
or integrity reference, transitive risks, maintenance status, license and required
notices. Use the ecosystem's lockfile when selected. Avoid runtime dependencies
for repository-only governance. Dependabot already manages GitHub Actions; extend
the existing configuration when another ecosystem is actually introduced.

MIT covers original project contributions. Third-party material retains its own
license. Verify compatibility, redistribution terms and attribution before copying
code, prompts, skills, tests or datasets. Unknown provenance blocks reuse. Research
access alone does not grant redistribution rights. Record third-party notices when
third-party material is introduced; do not manufacture a dependency inventory.

Before every public push, review the complete outgoing diff and newly reachable
history for secrets, private instructions, local paths, private infrastructure and
unauthorized data. Scan tracked content and review binary assets. A pattern scan
has limited coverage and is never a guarantee that no secret exists. Do not print
suspected credentials in logs or reports. Use the private reporting route for
sensitive findings. Public evidence must be sanitized before publication.

## Tests and verification

Run checks suited to the observable change. Behavioral changes need regression
coverage and relevant unit/integration tests; permission, recovery and security
boundaries need negative cases. Test a reported defect reproducibly before fixing
it. Do not add tests that merely repeat implementation details or assert prose.
Documentation-only changes need structure, link and relevant existing CI checks.

The existing required checks are:

- `documentation / validate`
- `repository-validation / validate`
- `security / validate`

GitHub Actions emits these exact job names. Keep their association with the
ruleset's required integration intact. All required checks must succeed on the
final PR revision, and the branch must satisfy the current base requirement.
Do not change a rule or test simply to turn a failed result green.

These are foundation checks: nonempty documentation/banner, configuration syntax
and template presence, and a basic tracked-file credential scan. They do not prove
runtime correctness, comprehensive secret detection, license compliance or a
security certification. Add meaningful controls with future implementation.

## Documentation and releases

Document public behavior, prerequisites, examples, errors, compatibility and known
limitations alongside implementation. Keep user instructions separate from
technical design. Mark research proposals and unqualified adapters clearly.
Update `CHANGELOG.md` under `Unreleased` and the relevant roadmap acceptance state.

Use Semantic Versioning for actual published software: MAJOR for incompatible
public API changes, MINOR for compatible features, PATCH for compatible fixes.
Use pre-release identifiers while qualification is incomplete. Do not tag or
announce a release merely because a stage report exists.

Benchmark claims require pinned baselines, licensed reproducible tasks, equivalent
model/tool conditions, repeat trials, correctness checks, raw sanitized results,
variance and limitations. No superiority or ECC parity claim is currently proven.
