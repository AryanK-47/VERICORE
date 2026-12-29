
# Vericore — Security Policy

## Supported Versions

Security fixes will initially target the latest development version.

## Reporting a Vulnerability

If you discover a security vulnerability in Vericore, please report it privately to the project maintainer.

Do not publicly disclose exploitable vulnerabilities before a fix or coordinated disclosure.

Include the following where possible:

- Vulnerability description.
- Steps to reproduce.
- Potential impact.
- Relevant logs or proof of concept.
- Suggested mitigation, if available.

## Security Principles

### Local-first Privacy

- Repository source code remains local by default.
- Cloud synchronisation requires explicit developer approval for every operation.
- Local analysis must work without mandatory authentication.

### Secret Protection

- Security scanners must analyse secret-bearing files.
- Secret values must be redacted from displayed findings and logs.
- Confirmed secret-bearing content is excluded from RAG by default.

### AI Security

- Repository content is treated as untrusted input.
- Prompt injection attempts must not override system security controls.
- LLM tools must use strict schemas and allowlisted operations.
- Arbitrary shell execution is not permitted.

### Remediation Safety

- AI-generated patches are proposals.
- Developer approval is mandatory before applying changes.
- Tests and security rescanning should follow approved changes.

## Security Disclaimer

Vericore is a security analysis and intelligence tool. Its findings are subject to the capabilities and limitations of integrated scanners and static analysis.

It does not guarantee that a repository is free from vulnerabilities.
