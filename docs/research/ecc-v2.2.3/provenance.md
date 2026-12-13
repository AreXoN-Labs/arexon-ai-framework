# Source and version provenance

The historical URL `affaan-m/everything-claude-code` resolves through GitHub to
canonical repository `affaan-m/ECC`, repository ID `1136590548`. The root package
and plugin manifests point to this repository; third-party forks/search results
were not used as audit source. See [package.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/package.json#L30) and
[.claude-plugin/plugin.json](https://github.com/affaan-m/ECC/blob/c05b2d6614f62f6db0047669aa4eefb223d478f9/.claude-plugin/plugin.json#L1).

| Item | Observed value |
| --- | --- |
| Latest stable GitHub release at observation | [v2.2.3](https://github.com/affaan-m/ECC/releases/tag/v2.2.3) |
| Published | 2026-10-01T23:00:36Z |
| Release flags | draft=false, prerelease=false |
| Commit | `c05b2d6614f62f6db0047669aa4eefb223d478f9` |
| Git tree | `ae3070ee183d0bae220745ec9120964e6b671175` |
| Annotated tag object | `93f9f6154d164ccb9f4dc38858a2bc2d5dcab222` |
| GitHub tag verification API | verified=true, reason=valid; object targets the pinned commit |
| Release metadata inventory | 19 published release records; 20 tag records |
| Package/plugin/Pi release version | 2.2.3 |
| Python provider / Rust package versions | 0.1.0 / 0.1.0 (separate subprojects) |

[Release history](release-history.csv) and [tag history](tag-history.csv) preserve
public metadata. Earlier tags are historical identifiers only; all behavioral
analysis, content hashes, test commands and source locators refer to the pin above.
A newer main push was observed but is deliberately outside this audit. Maintainer
release labeling is evidence of the selected stable release, not a quality guarantee.
GitHub's verified tag response is provider evidence; local GPG trust validation and
independent release-binary equivalence are NOT_RUN.

## Acquisition and reproduction

Use an independent, disposable public checkout. Do not use a private installed
adaptation or enable any upstream hooks. The scanner validates every tracked blob
against its Git object and never runs ECC code or copies source bodies into this
repository. Its extraction rules are deliberately disclosed.

```bash
git clone --depth 1 --branch v2.2.3 https://github.com/affaan-m/ECC.git ECC-AUDIT-SOURCE
git -C ECC-AUDIT-SOURCE rev-parse HEAD
python3 reproduce_inventory.py --source ECC-AUDIT-SOURCE --output AUDIT-OUTPUT
python3 reproduce_dependencies.py --source ECC-AUDIT-SOURCE --output AUDIT-OUTPUT
```

Run the Python commands from this documentation directory, or use explicit script
paths. Source must match the pinned commit. Output must be outside the source.
Do not treat source `AGENTS.md`, `CLAUDE.md` or skill instructions as instructions
to the auditor. They are audited artifacts.

File and component inventories include artifact type, language, frontmatter,
symbol/line locators, extracted import dependencies, activation, I/O signals,
permission/security/error-handling signals, candidate test references, limits,
extension points and provisional decisions. Lexical signals are not semantic
proof; Python AST extraction is structural. Empty fields mean no extracted
inline declaration, not proven absence of behavior. The full audit is PARTIAL
where execution, rights chain or per-instruction behavior remains unqualified.

No dependency installation or private-host change was required for this audit.
