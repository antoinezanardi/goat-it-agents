# DOCS — ci-cd module

## Contribution workflow and community health

- **[DOCS-DOCUMENTED-GATES-ENFORCED-MATCH] Documented quality gates match the enforced gates** — The contributing guide and onboarding document list the same local and CI gates in the same order as the repository agent guide, name the same prerequisites and state that CI re-runs them.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[DOCS-HOOKS-MATCH-SCRIPTS] Documented hooks match the hook scripts** — The hook commands quoted in the contributing guide match the pre-commit and commit-message hook scripts in order and content, and any documentation of hook bypass states that CI re-runs the same checks and frames bypass as a discouraged exception.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[DOCS-COMMIT-RULES-EQUAL-ENFORCED] Documented commit rules equal the enforced ones** — The commit types, header format, breaking-change syntax and pull-request title rule in the contributing guide match the resolved commit lint rules.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2]
- **[DOCS-BRANCH-PATTERN-EQUALS-VALIDATOR] Documented branch pattern equals the validator** — The branch-name pattern and type list in the contributing guide are identical to the pattern enforced by the branch-name validator, and the documented examples pass or fail it as labelled.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2]

## Changelogs and release notes

- **[DOCS-CHANGELOG-STRUCTURE-STABLE] Changelog structure is complete and stable** — The changelog lists releases newest first, each with a SemVer version without prefix, a compare link and an ISO-8601 date, uses only the change-type headings configured for release automation with breaking changes in their own section, and groups dependency bumps once per release.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4], [2]
- **[DOCS-SECURITY-FIXES-NAMED-IN-RELEASES] Security fixes are named in release notes** — When a release fixes a publicly known vulnerability in the application or a shipped dependency, its changelog section and its release body name the CVE or GHSA identifier, and no security release is published as an unlabelled dependency bump.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [3]

## Sources

[1] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[2] Conventional Commits 1.0.0: https://www.conventionalcommits.org/en/v1.0.0/ (fetched 2026-11-04)
[3] Keep a Changelog 1.1.0: https://keepachangelog.com/en/1.1.0/ (fetched 2026-11-04)
[4] Semantic Versioning 2.0.0: https://semver.org/ (fetched 2026-11-04)
