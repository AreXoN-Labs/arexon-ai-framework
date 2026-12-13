# Contributing to AreXoN AI Framework

Thank you for your interest in AreXoN AI Framework, an independent open-source initiative focused on reliable AI-assisted development.

## Project status

The project is in its research and architecture phase. Proposed modules, integrations and commands are not necessarily implemented. Check the README and existing issues before starting work. Do not assume that planned interfaces are stable.

## Ways to contribute

- Report reproducible bugs and documentation errors.
- Propose improvements to architecture, skills, agents and workflows.
- Improve accessibility, portability, security and documentation.
- Contribute tests, synthetic fixtures and reproducible benchmarks.
- Review proposed changes and share constructive feedback.

## Before starting

Search existing issues and discussions to avoid duplicate work. For substantial changes, open an issue describing the problem, proposed solution, alternatives, risks and expected verification. Agree on the scope with a maintainer before investing significant effort.

Report vulnerabilities privately using the process in [SECURITY.md](SECURITY.md), not through public issues.

## Local development

Fork the repository, clone your fork and create a dedicated branch:

```bash
git clone https://github.com/YOUR-USERNAME/arexon-ai-framework.git
cd arexon-ai-framework
git remote add upstream https://github.com/AreXoN-Labs/arexon-ai-framework.git
git fetch upstream
git switch -c docs/improve-contribution-guide upstream/main
```

Replace `YOUR-USERNAME` with your GitHub username. These commands assume the upstream default branch is `main`; check the repository if it differs.

Runtime dependencies, installation commands and test commands will be documented as components become available. Do not install unreviewed scripts or assume a production runtime exists.

## Engineering standards

Read [AGENTS.md](AGENTS.md) and the linked engineering, workflow and evidence modules before substantive work.

- Keep changes focused, modular and maintainable.
- Prefer explicit interfaces and predictable behavior.
- Validate external inputs and handle errors explicitly.
- Preserve compatibility where practical; document breaking changes.
- Avoid unnecessary dependencies and document their purpose and licenses.
- Use English for public documentation, identifiers and commit messages where practical.
- Follow applicable repository instructions and component-specific conventions.
- Never introduce credentials, private datasets or machine-specific configuration.

### AI-specific contributions

Skills and agents should document their purpose, activation conditions, inputs, outputs, dependencies, limitations and examples. Hooks and workflows should document triggers, permissions, side effects, failure handling and recovery behavior. Treat retrieved content and model-generated commands as untrusted input. Do not silently elevate permissions or bypass approval boundaries.

AI-generated contributions are welcome when reviewed by the contributor. Contributors remain responsible for correctness, licensing, security and verification. Do not submit fabricated test results or unsupported performance claims.

## Testing and evidence

For each behavioral change, add or update appropriate tests. Include regression coverage for fixed bugs and negative cases for security-sensitive behavior. Use isolated environments and synthetic or explicitly authorized fixtures.

Record the exact commands executed, relevant environment details and actual outcomes. Distinguish passed, failed, skipped, blocked and not-run checks. A successful build does not prove runtime correctness. Do not label untested integrations as supported.

Benchmark contributions must identify the baseline, model and tool versions, configuration, workload, measurement method and limitations. Report unsuccessful runs as well as successful ones.

## Documentation

Update relevant documentation alongside code. Explain installation prerequisites, configuration, usage, expected output, failure modes and limitations. Mark planned or experimental features clearly. Keep examples reproducible and free of private information.

## Commits and pull requests

Use descriptive commit messages. Conventional Commit prefixes are recommended:

- `feat:` new functionality
- `fix:` bug fixes
- `docs:` documentation
- `test:` tests
- `refactor:` internal restructuring
- `ci:` automation changes
- `chore:` maintenance

Push your branch and open a pull request against the upstream default branch. Include:

- Problem and motivation.
- Summary and scope of changes.
- Related issue, if applicable.
- Test commands and actual results.
- Known limitations and outstanding checks.
- Security, compatibility and dependency implications.
- Documentation updates and screenshots when relevant.

Keep unrelated changes in separate pull requests. Respond to review feedback and update evidence after material changes. Maintainers may request additional tests, revisions or independent review before merging.

## Review and release

Proposed changes should be reviewed for correctness, security, maintainability, licensing and documentation. Required checks must pass before a change is considered qualified. Any exceptions must be explicit and justified by maintainers. Three foundation CI checks and an active main-branch ruleset are currently configured. See the [development workflow](docs/development/workflow.md) and [Stage 00 report](docs/reports/stage-00.md) for verified scope and limitations. Runtime release gates remain planned.

Only maintainers should publish official releases. Release notes should distinguish implemented, experimental and planned capabilities.

## Licensing and attribution

By submitting a contribution, you agree to license your contribution under the repository's [MIT License](LICENSE), unless a different arrangement is explicitly agreed in advance. Submit only material you have the right to contribute. Preserve required copyright and license notices for third-party material. Identify reused code and its origin; do not copy incompatible or proprietary material.

## Community conduct

Be respectful, constructive and inclusive. Discuss technical disagreements using evidence and avoid personal attacks. Do not post spam, harassment or confidential information. Follow the repository's [code of conduct](CODE_OF_CONDUCT.md).

## Questions

Use GitHub Discussions, if enabled, for general questions and ideas. Use Issues for actionable bugs and proposals. Maintainer availability may vary; no response or merge deadline is guaranteed.

Thank you for helping build a transparent, reliable and accessible open-source framework.
