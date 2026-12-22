# CICD — github module

## Repository governance

- **[CICD-PROTECTED-BRANCH-PUSH-DELETION-BLOCK] Protected branches block deletion, force pushes and direct pushes** — Active branch rulesets protect every documented protected branch against deletion, non-fast-forward updates and direct pushes by requiring a pull request.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], [6], project: @decision
- **[CICD-REQUIRED-STATUS-CHECKS-MERGE-JOBS] Required status checks match merge-blocking jobs** — The protected-branch rulesets require every merge-blocking validation job of the pull-request pipeline, enable strict up-to-date required checks, and reference no renamed or deleted check.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [2], [1], project: @decision
- **[CICD-REVIEW-PROTECTION-ENFORCED-EXCEPTION-DOCUMENTED] Review protection is enforced or its exception is documented** — Pull-request review protection requires an approving review, code-owner review, stale-approval dismissal, unresolved-thread blocking and last-push approval, or a documented single-maintainer exception records a revisit trigger; under the exception, stale-approval dismissal and unresolved-thread blocking stay active and last-push approval is enabled only alongside a positive required approval count.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [1], project: @decision
- **[CICD-RULESET-BYPASS-ACTORS-FORBIDDEN] No branch ruleset allows bypass actors** — Every active branch ruleset has an empty bypass list, so no actor, administrators included, is exempt from its protections.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [1]
- **[CICD-SIGNED-COMMITS-REQUIRED] Signed commits are required** — The rulesets on every documented protected branch require signed commits.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1], project: @decision
- **[CICD-DEFAULT-TOKEN-READ-ONLY] Default workflow token is read-only** — The repository setting for the default workflow token is read-only and workflows cannot approve pull-request reviews.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [3]
- **[CICD-CODEOWNERS-CONFIG-VALIDATION-CLEAN] Code ownership configuration has no validation errors** — The repository code-owners validation reports zero errors, so no ownership line is silently skipped.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [4]
- **[CICD-SENSITIVE-PATHS-OWNED] Sensitive paths have explicit owners** — The code-owners file assigns owners to workflow and action definitions, itself, container and dependency-policy files and release configuration, with these patterns placed after any catch-all because the last matching pattern wins.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4]
- **[CICD-BUS-FACTOR-DOCUMENTED] Bus factor is documented** — At least two people can approve pull requests and publish a release, or the single-maintainer situation and its continuity plan are recorded in a decision.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [5], [4], project: @decision

## Sources

[1] GitHub Docs: About rulesets — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets — fetched 2026-11-04 (live docs)
[2] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-11-04 (main branch)
[3] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-10-31 (live docs)
[4] GitHub Docs: About code owners — https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners — fetched 2026-11-04 (live docs)
[5] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
[6] semantic-release: Configuration — https://semantic-release.gitbook.io/semantic-release/usage/configuration — fetched 2026-10-31 (semantic-release 25.0 installed; page superseded by semantic-release.org)
