# SUP — github module

## Vulnerability management

- **[SUP-REPOSITORY-VULNERABILITY-ALERTS-ENABLED] Repository vulnerability alerts are enabled** — Repository vulnerability alerts are enabled and cover both direct and transitive dependencies.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [1], [2], [9], [10], project: @decision
- **[SUP-DEPENDENCY-REVIEW-ON-PULL-REQUESTS] Dependency review on pull requests** — A dependency-review check runs on every pull request, fails it when the pull request introduces an advisory at or above the documented severity threshold and reports what it found.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision

## Secret-leak prevention

- **[SUP-SECRET-SCANNING-ENABLED] Secret scanning enabled** — Repository secret scanning is enabled.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [4], [5], [6]
- **[SUP-PUSH-PROTECTION-ENABLED] Push protection enabled** — Repository-level push protection is enabled.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [6], [5]
- **[SUP-CUSTOM-PUSH-PROTECTION-PATTERNS] Custom push-protection patterns** — Push protection, with built-in and custom patterns, covers every credential type the project uses.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [6]
- **[SUP-PUSH-PROTECTION-BYPASSES-REVIEWED] Push-protection bypasses reviewed** — No push-protection bypass stays unreviewed within the documented lookback window; every bypass is resolved and its reason recorded.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [6], project: @decision

## Supply-chain posture

- **[SUP-SCORECARD-WIRED] OpenSSF Scorecard wired** — A Scorecard workflow runs on a schedule and publishes its results, and a target score is recorded and tracked.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7]
- **[SUP-SCORECARD-SCORE-AT-TARGET] Scorecard score meets the documented target** — The latest published OpenSSF Scorecard aggregate score meets the documented target score, and every check scoring below the maximum has a recorded reason.
  Evidence: `manual` · Diff: ✗ · Severity: low · Src: [7], project: @decision
- **[SUP-BEST-PRACTICES-BADGE-PASSING] OpenSSF Best Practices badge passing** — The repository holds the OpenSSF Best Practices badge at the passing level, with the criteria answers kept current.
  Evidence: `manual` · Diff: ✗ · Severity: info · Src: [8]

## Sources

[1] GitHub Docs: About Dependabot alerts — https://docs.github.com/en/code-security/dependabot/dependabot-alerts/about-dependabot-alerts (fetched 2026-11-04)
[2] GitHub REST API: Check if vulnerability alerts are enabled — https://docs.github.com/en/rest/repos/repos#check-if-vulnerability-alerts-are-enabled-for-a-repository (fetched 2026-11-04)
[3] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-10-31 (accessed 2026-10-31)
[4] GitHub Docs: About secret scanning — https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning (fetched 2026-11-04)
[5] GitHub REST API: Get a repository (`security_and_analysis`) — https://docs.github.com/en/rest/repos/repos#get-a-repository (fetched 2026-11-04)
[6] GitHub Docs: About push protection — https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection (fetched 2026-11-04)
[7] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-10-31 (main branch)
[8] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (accessed 2026-10-31)
[9] Renovate: Upgrade best practices — https://docs.renovatebot.com/upgrade-best-practices/ — fetched 2026-10-31 (docs for Renovate 44.198)
[10] Renovate: Configuration options — https://docs.renovatebot.com/configuration-options/ — fetched 2026-10-31 (docs for Renovate 44.198)
