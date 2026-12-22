# SEC — github module

## Vulnerability disclosure

- **[SEC-SECURITY-POLICY-VERSIONS-CHANNEL-RESPONSE-TIME] Security policy names versions, channel and response time** — A security policy file at the repository root or in the GitHub community-health folder names the supported versions, the private vulnerability reporting channel and the expected response time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [5], [3], project: @decision
- **[SEC-PRIVATE-VULNERABILITY-REPORTING-ENABLED] Private vulnerability reporting is enabled** — The repository's private vulnerability reporting setting is enabled, so external reporters can open a private advisory.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: [3]
- **[SEC-SENSITIVE-FINDING-PRIVATE-DRAFT-ADVISORY-TRIAGE] Sensitive findings are triaged as private draft advisories** — Every sensitive finding is handled through a private channel, filed as a private draft security advisory (or the maintainer's explicitly chosen private channel) or recorded with a maintainer triage outcome (accepted risk, false positive, not applicable or skipped) in the report; non-sensitive findings go to public issues carrying the audit label unless the maintainer records another triage outcome, the report records the advisory identifier and URL when an advisory is filed, and no exploitable detail appears in any public artifact before remediation.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [4], project: @decision

## Sources

[1] GitHub Docs: Privately reporting a security vulnerability — https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability (fetched 2026-11-04)
[2] OWASP Vulnerability Disclosure Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html (fetched 2026-11-04)
[3] GitHub REST API: Check private vulnerability reporting — https://docs.github.com/en/rest/repos/repos#check-if-private-vulnerability-reporting-is-enabled-for-a-repository (fetched 2026-11-04)
[4] GitHub Docs: About repository security advisories — https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/about-repository-security-advisories (fetched 2026-11-04)
[5] RFC 9116 A File Format to Aid in Security Vulnerability Disclosure — https://www.rfc-editor.org/rfc/rfc9116 — fetched 2026-10-31 (March 2022)
