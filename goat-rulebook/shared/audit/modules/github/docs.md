# DOCS — github module

## Contribution workflow and community health

- **[DOCS-CONTRIBUTION-FLOW-CONSISTENT] Contribution flow is consistent everywhere** — The contributing guide, the README, the pull-request template and any pull-request helper script agree on the documented branching flow: contributions branch from and target the documented integration target, and no document instructs opening a contribution pull request against a release-only branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[DOCS-PULL-REQUEST-TEMPLATE-WORKFLOW] Pull-request template mirrors the enforced workflow** — Issue and pull-request templates exist; the pull-request template asks for the linked issue and a description, and its checklist maps one-to-one to the enforced gates, branch and title rules, documentation update and code-of-conduct reading, with no missing and no invented gate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [1], [4], project: @decision
- **[DOCS-PR-EXPECTATIONS-CONSISTENT] PR expectations are stated and consistent** — The contributing guide and the pull-request template agree on pull-request size, description, linked issue and required evidence, which for user-interface changes includes screenshots and an accessibility note.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1]
- **[DOCS-ISSUE-FORMS-STRUCTURED-REPORTS] Issue forms require structured bug reports** — Each issue form declares a name, a description and at least one required field; the bug form requires reproduction steps, expected and actual behaviour and a version; and the template configuration disables blank issues and exposes working contact links that resolve on the default branch.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [2]
- **[DOCS-HEALTH-CONTACTS-CONSISTENT] Community health contacts are real and consistent** — Exactly one contributing guide exists in a GitHub-recognized location, every link to it targets that location, the code of conduct names a working reporting channel equal to the one quoted in the contributing guide, and the README or contributing guide offers at least two contact means with an expected response time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [2]

## Sources

[1] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[2] GitHub Docs — About issue and pull request templates: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates (fetched 2026-11-04)
[3] GitHub Docs: Creating a default community health file — https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file — fetched 2026-10-31 (undated live docs)
[4] Google SRE book, Appendix E: Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-11-04 (book text 2017)
