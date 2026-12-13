# Testing and verification analysis

| Check | Result | Scope and limitation |
| --- | --- | --- |
| Canonical metadata and exact source pins | PASS | 43 public repositories, one source SHA each; latest release kept separate |
| Full tree responses | PASS | No truncation; 186363 blob paths enumerated, not audited semantically |
| Selected source byte integrity | PASS | 457 files / 12964133 bytes, Git blob hash+size and SHA-256 registered |
| Capability locator integrity | PASS | 115 mappings resolve to selected file sections at the source pin |
| Automated register validation | See validation-results.json | Structural consistency and optional source-cache integrity; not proof of semantic correctness |
| Independent research review | See review.md | AI reviewer, not human GitHub approval or external runtime audit |
| External source test execution | NOT_RUN | No verified isolated execution environment was established; no untrusted tests/installers/models launched |
| Installation/update/OS/provider qualification | NOT_RUN | Package engines and test/config source do not replace actual platform runs |
| Comparable benchmarks | NOT_RUN | No scores, productivity improvement, parity, superiority or token savings measured |
| Transitive security/license resolution | NOT_RUN | Selected manifests are declarations, not resolved artifact SBOM or rights chain |
| AreXoN repository CI | PR verification record | Three required foundation jobs; distinct from competitor tests |

Test-source availability is recorded per project. These files were statically
inspected in selected sections, not counted as passing cases or percentage
coverage. Selected CI YAML demonstrates configuration only; no upstream CI result
is promoted to local runtime qualification. Absence of a selected test is a sample
limit, not evidence that upstream lacks tests.

Reproduce metadata validation from the repository root:

```bash
python3 docs/research/ecosystem-2026-12/validate_research.py
```

Optional `--source-cache DIRECTORY` checks selected source bytes and exact claim
locators against the corpus layout `SOURCE_ID/files/RELATIVE_PATH`. Reacquire from
public Git tree/blob APIs at the registered commit; check tree truncation and blob
IDs before interpreting source. This validator reads data only, never imports or
executes external source. The source corpus itself is not redistributed.

Future runtime qualification needs approved isolated disposable environments,
no private credentials/data, pinned artifacts/dependencies and licensed fixtures.
Prioritize denied filesystem/network/process operations, instruction precedence
and delivery, crash/retry idempotency, checkpoint corruption, memory poisoning/
isolation/deletion, cancellation and reproducible cost/quality comparisons.
