# CICD — ci-cd module

## Workflow hardening

- **[CICD-REMOTE-ACTION-SHA-PINNING] Remote action references pin immutable commit SHAs** — Every remote action and reusable-workflow reference in workflows and composite actions, including sub-path actions, resolves to a full-length commit SHA annotated with a version comment; only local references are exempt and no tag or branch reference remains.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [3], [5]
- **[CICD-TOP-LEVEL-PERMISSIONS-READ-ONLY] Top-level workflow permissions are read-only** — Every workflow declares a top-level permissions block that is empty or limited to read access on repository contents, so no job inherits a write-capable or repository-default token scope.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [4], [15], [5]
- **[CICD-WRITE-SCOPES-JOB-LEVEL] Write scopes are granted per job** — Each job is granted only the scopes it requires: every write permission is granted at job level only on the jobs that call the matching API, and no workflow grants write access at workflow level or uses a blanket write-all scope.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [4]
- **[CICD-PRIVILEGED-WORKFLOW-TRIGGER-FORBIDDEN] No privileged pull-request or issue-comment triggers** — No workflow uses `pull_request_target` or `issue_comment`, pull-request automation runs on `pull_request` with a read-only fork token, and a `workflow_run` trigger exists only with a documented reason and checks out the trusted default branch, never the triggering pull-request head; no workflow checks out or executes pull-request head code under a privileged trigger, and no fork-originated code receives a repository write token.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [1], [2], [4], [14], [5], project: @decision
- **[CICD-WORKFLOW-EXPRESSION-INJECTION-GUARD] No expression injection in workflow run steps** — No run step body or inline script action interpolates event-controlled, input-controlled or step-output expressions directly into executed code; such values flow through environment variables and are referenced as quoted shell variables.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [4]
- **[CICD-CHECKOUT-CREDENTIALS-NOT-PERSISTED] Checkout credentials are not persisted** — Every checkout step disables credential persistence, except in a job that pushes to the repository, where persistence or an explicit token is set deliberately.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [4]
- **[CICD-STEP-SCOPED-SECRET-INJECTION] Secrets are scoped to the step that consumes them** — Every secret is set only on the step that consumes it, never at workflow or job scope where unrelated or third-party steps receive it, and reusable-workflow calls pass an explicit secrets map instead of inheriting all secrets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [4]
- **[CICD-PULL-REQUEST-PRODUCTION-CREDENTIAL-FREE] Pull-request jobs receive no production credentials** — Pull-request-triggered jobs receive no production credentials or production host targets: pull-request builds use non-production values, and production secrets are reachable only from integration or release push jobs or environment-gated jobs.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2]
- **[CICD-PERSONAL-TOKENS-MINIMIZED] Personal access tokens are minimized** — Every personal access token is fine-grained, limited to a single repository, expiring and restricted to the scopes its job needs, and the built-in workflow token is used wherever it suffices.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [2]
- **[CICD-RELEASE-CONTENT-CACHE-ISOLATED] Release content is isolated from caches** — Workflows that publish or write repository state never feed cache-restored files into release content, pull-request bodies or images, and the caches they restore cannot be seeded by pull-request runs.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [4]
- **[CICD-ARTIFACTS-RUN-SCOPED-SHORT-LIVED] Artifacts are run-scoped and short-lived** — Every artifact exchanged between jobs carries a run-and-attempt scope in its name, expires within the documented retention limit, and its consumer fails on a missing or duplicate artifact.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CICD-AUTOMATION-TRUST-ACTOR-SPOOF-GUARD] Automation trust checks cannot be spoofed through the actor** — Every condition that skips or trusts an automation identity tests the pull-request author login or an application identity, never the triggering actor.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4]
- **[CICD-THIRD-PARTY-ACTIONS-VETTED] Third-party actions are vetted** — Every action not owned by GitHub is maintained and not archived, and receives only the token it needs.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1], [5]
- **[CICD-WORKFLOW-LINT-SECURITY-AUDIT] Workflows are linted and security-audited in CI** — A pull-request job runs both a workflow linter and a workflow security auditor over all workflow and composite-action definitions and fails on any finding.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [4]
- **[CICD-JOB-BOUNDED-TIMEOUT] Every job declares a bounded timeout** — Every job that runs steps declares a bounded execution timeout; jobs that only invoke a reusable workflow rely on the callee's job timeouts.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4]

## CI completeness

- **[CICD-PULL-REQUEST-CI-QUALITY-GATES] Pull-request CI runs every documented quality gate** — Pull-request CI runs every documented repository quality gate and required validation job for changes targeting the protected branches, each in a merge-blocking job.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [6], project: @decision
- **[CICD-QUALITY-GATE-SILENT-FAIL-FORBIDDEN] No quality gate can fail silently** — No quality-gate step is made non-fatal through soft-fail settings, command-level error suppression or a disabled shell error mode; a failed gate always fails its job.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], project: @decision
- **[CICD-AUTOMATION-REFERENCED-SCRIPT-EXISTS] Every script referenced by automation exists** — Every package script and repository script path invoked by workflows, composite actions and Git hooks exists in the package manifest or on disk.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision
- **[CICD-STATIC-SECURITY-ANALYSIS-PULL-REQUEST-RELEASE] Static security analysis covers pull requests and releases** — Static code security analysis of the project languages and production source runs on every pull request, protected-branch targets included, and on every push to the release branch, uploads its results, and write access to security findings is scoped to that analysis job only.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [5], [6], [16], [2]
- **[CICD-SCHEDULED-CI-RUN] CI also runs on a schedule** — A scheduled trigger at least weekly runs code scanning and the build, lint and test gates against the default branch, so analysis-rule updates and toolchain drift surface without pull-request activity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [6]

## Release engineering

- **[CICD-RELEASE-AUTOMATION-BRANCH-WORKFLOW-MATCH] Release automation branches match release workflows** — Release automation configures only branches on which a workflow runs the release tool or a documented release preview, and every release invocation resolves the same shared root release configuration.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7]
- **[CICD-RELEASE-PUBLICATION-BRANCH-SCOPED] Release publication runs only from the release branch** — The release publication job runs only on pushes to the release branch, checks out without persisted credentials and authenticates through a dedicated release token.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [6]
- **[CICD-RELEASE-BRANCH-SOURCE-INTEGRATION-ENFORCED] Release branch rejects non-integration pull requests** — When the documented release model uses an integration and release branch, the release-branch protection workflow fails every pull request into the release branch whose head is not the integration branch, and no workflow merges into the release branch from another branch.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [5], project: @decision
- **[CICD-RELEASE-GATED-BY-GATES] Release is gated by green quality jobs** — The release publication job depends on the blocking quality jobs of the same run and commit, so a failing release branch never publishes a tag, a release or a production deploy.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [6]
- **[CICD-COMMIT-TYPE-SEMVER-INCREMENT-POLICY] Commit types map to documented version increments** — Release rules map commit types to semantic version increments per the documented policy: features to minor, fixes to patch and breaking changes, signalled by the documented commit markers, to major; any additional releasing type is a documented choice.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], [9], [7], project: @decision
- **[CICD-TAG-EQUALS-MANIFEST-VERSION] Release tag equals the manifest version** — Every release tag follows the documented tag format, is strict and unique SemVer, equals the version manifest of the documented release model of the tagged commit and the matching changelog heading, and has a published GitHub Release.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [6], [8], [7], project: @decision
- **[CICD-RELEASE-TAGS-PROTECTED] Release tags are protected** — A tag ruleset restricts creation, update and deletion of release tags to the release automation identity.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [10], [6]
- **[CICD-RELEASE-VERSION-CHANGELOG-PRETAG-COMMIT] Release version and changelog are committed before tagging** — When the documented release model uses an integration and release branch, the release version commit and generated changelog originate on the integration branch and reach the release branch through the release pull request before the tag is created, so the release pull request, tag and changelog heading name the same version and release publication pushes no release commit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [7]
- **[CICD-RELEASE-PROCESS-DOCUMENTED] Release process is documented end to end** — The documented release process covers the chain from Conventional commit through release pull request, release publication, and the documented deployment model's image build and production deploy, including the branch rules, the release authority and a link to the rollback procedure.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [6], [11], project: @decision
- **[CICD-RELEASE-BRANCH-SYNCED-BACK] Released state is synced back to the integration branch** — When the documented release model uses an integration and release branch, after a published release the release workflow syncs the released state back to the integration branch through a pull request without direct pushes, using a Conventional Commit message, so release tags stay reachable, and a merge conflict fails the job instead of forcing the push.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [9], project: @decision

## Deploy safety and credentials

- **[CICD-RELEASE-DEPLOY-SERIALIZED] Release and deploy runs are serialized** — Release, release pull-request and deploy workflows use a stable concurrency group per branch or environment that never falls back to a per-run identifier, and never cancel a running release or deploy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [12]

## Dependency automation

- **[CICD-RENOVATE-PIN-DIGEST-RELEASE-AGE-FLOOR] Update automation targets the documented branch** — Dependency update automation keeps every action pin current with digest pinning, delays upgrades until the documented release-age floor, bases update pull requests on the documented integration target branch and runs the standard pull-request pipeline on them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision

## CI efficiency

- **[CICD-SUPERSEDED-PULL-REQUEST-CONCURRENCY-CANCEL] Superseded pull-request runs are cancelled** — Every pull-request-triggered workflow declares a concurrency group per workflow and pull request with cancellation of in-progress runs enabled.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], [12]
- **[CICD-NO-DUPLICATE-CI-RUNS] No duplicate CI runs** — A commit runs each gate once per trigger: workflows sharing a trigger do not repeat the same job, and the release branch re-runs only the jobs whose outputs it consumes.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [12]

## Hooks and commit enforcement

- **[CICD-COMMIT-MESSAGE-HOOK-VALIDATION] Commit messages are validated at commit time** — The commit-message hook validates the edited message against the configured Conventional Commits rules, which extend the Conventional Commits preset, and enforces the documented commit-message rules.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [13], project: @decision
- **[CICD-PRECOMMIT-HOOK-LOCAL-GATES] Pre-commit hook runs the documented local gates** — The pre-commit hook executes the documented local gate sequence in order, including branch-name validation, staged-file fixes, type checking and the unit tests affected by the staged files, failing fast through the repository package manager, scoped to staged changes where the policy says so, through the same scripts CI runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [17], project: @decision
- **[CICD-PULL-REQUEST-CI-HOOK-RULES] Pull-request CI re-enforces the hook rules** — Because local hooks can be skipped, a pull-request job validates the head branch name and the commit messages of the pull-request range against the hook rules.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [9], [13], project: @decision
- **[CICD-PR-TITLES-LINTED-ALL-TARGETS] Pull-request titles are linted on every merge target** — Pull-request titles are validated against Conventional Commits, including the header length limit of the commit rules, on every event that changes them and for every base branch whose title becomes a commit header.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [9], [13], project: @decision
- **[CICD-COMMIT-TYPE-ENFORCEMENT-PARITY] Allowed commit types agree across every enforcement point** — The allowed commit types are identical across commit-message validation, pull-request title validation, branch-name validation, review automation and release rules; no type is accepted in one place and rejected in another.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [13]

## Sources

[1] OWASP Top 10 CI/CD Security Risks (CICD-SEC-1…10) — https://owasp.org/www-project-top-10-ci-cd-security-risks/ — fetched 2026-11-04 (live page)
[2] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-11-04 (live docs)
[3] Renovate: GitHub Actions manager — https://docs.renovatebot.com/modules/manager/github-actions/ — fetched 2026-11-04 (live docs)
[4] zizmor: Audit Rules — https://docs.zizmor.sh/audits/ — fetched 2026-11-04 (live docs)
[5] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-11-04 (main branch)
[6] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
[7] semantic-release: Configuration — https://semantic-release.gitbook.io/semantic-release/usage/configuration — fetched 2026-11-04 (semantic-release 25.0.9 installed)
[8] Semantic Versioning 2.0.0 — https://semver.org/ — fetched 2026-11-04 (SemVer 2.0.0)
[9] Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/ — fetched 2026-11-04 (v1.0.0)
[10] GitHub Docs: About rulesets — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets — fetched 2026-10-31 (live docs)
[11] Google SRE book, Appendix E: Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-11-04 (book text 2017)
[12] GitHub Docs: Control the concurrency of workflows and jobs — https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency — fetched 2026-11-04 (live docs)
[13] commitlint: @commitlint/config-conventional README — https://github.com/conventional-changelog/commitlint/blob/master/%40commitlint/config-conventional/README.md — fetched 2026-11-04 (@commitlint/config-conventional 21.2.4 installed)
[14] GitHub Docs: Workflow syntax — `pull_request` and `pull_request_target` — https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#onpull_requestpull_request_targetbranchesbranches-ignore (fetched 2026-11-04)
[15] GitHub Docs: Workflow syntax — `permissions` — https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#permissions (fetched 2026-11-04)
[16] GitHub Docs: About code scanning with CodeQL — https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql (fetched 2026-11-04)
[17] JavaScript & Node.js testing best practices: https://github.com/goldbergyoni/javascript-testing-best-practices (fetched 2026-11-04)
