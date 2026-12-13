# Security Policy

## Project status

AreXoN AI Framework is in early development. No production-ready release or security certification is currently claimed. Do not rely on experimental components to protect production systems or sensitive information.

## Supported versions

| Version | Security support |
| --- | --- |
| Development branch (`main`) | Best-effort review |
| Future stable releases | To be defined before the first stable release |

## Reporting a vulnerability

Please report suspected vulnerabilities privately through the repository's **Security → Report a vulnerability** feature, if enabled:

https://github.com/AreXoN-Labs/arexon-ai-framework/security

If private vulnerability reporting is unavailable, contact the maintainer privately through an available contact method. Do not post exploit details, credentials, or sensitive logs in public issues or discussions. If no private channel is available, request one without disclosing vulnerability details.

Include the following information where possible:

- Affected version or commit SHA.
- Affected component and operating system.
- Preconditions and reproducible steps using synthetic data.
- Expected and observed behavior.
- Potential impact and affected trust boundaries.
- Sanitized logs or a minimal proof of concept.
- Suggested mitigation, if known.

Never include real credentials, personal information, or confidential project data.

## Response and coordinated disclosure

The maintainer aims to acknowledge reports within seven days, subject to availability. This is a target, not a guaranteed service-level agreement.

Reports will be assessed for reproducibility, severity, affected versions, and remediation options. Where appropriate, fixes and security advisories will be coordinated with reporters. Please allow reasonable time for investigation and remediation before public disclosure.

## Security research scope

Research should be limited to systems and accounts you own or have explicit permission to test. Use isolated environments and synthetic data. Avoid service disruption, unauthorized access, persistence, and collection of third-party information.

## Security design requirements

The following are planned engineering requirements, not claims of implemented controls:

- Least-privilege execution and explicit permission boundaries.
- User approval for sensitive or destructive operations.
- Isolation of project configuration, credentials, and execution environments.
- Validation of untrusted instructions, skill packages, hooks, and tool output.
- Protection against prompt injection, unsafe command execution, and path traversal.
- Restricted access to secrets and redaction of sensitive logs.
- Dependency pinning, license review, and supply-chain verification.
- Evidence-based testing, audit trails, and controlled releases.
- Safe update and rollback procedures.
- Clear separation between public code and private project data.

## AI-specific risks

AI-generated output is untrusted until independently validated. Skills, agents, hooks, MCP integrations, and external documents may introduce unsafe instructions or executable behavior. Automated workflows must not treat model output as authorization to access secrets, change permissions, or deploy software.

## Contributor requirements

Contributors must not commit secrets, authentication tokens, private datasets, or machine-specific credentials. Security-sensitive changes should include tests and documented threat assumptions. Proposed dependencies and executable extensions should be reviewed before adoption.

## Release security

Foundation CI includes a basic tracked-file credential scan. GitHub secret scanning and push protection are enabled as observed in the Stage 00 audit; these do not constitute comprehensive security qualification. Before a stable release, the project still needs substantive dependency review, runtime regression/security testing, documented supported versions, and a verified private vulnerability reporting channel. Release documentation will distinguish implemented controls from planned capabilities.

## Policy updates

This policy will evolve with the framework. Material changes will be documented in the repository history.

Thank you for helping improve the security of AreXoN AI Framework.
