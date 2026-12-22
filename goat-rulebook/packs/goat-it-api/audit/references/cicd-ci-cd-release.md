# CICD — CI/CD, release & repository governance

Scope: how code reaches production for this API repository — workflow hardening and trigger safety, continuous-integration completeness and gate enforcement, repository rulesets and governance, release engineering and semantic versioning discipline, commit, branch and pull-request policy enforcement, deployment credential safety, package publication, dependency automation alignment and repository script quality gates.

The professional bar: every quality gate is enforced on the path to merge and release, automation runs with least privilege and immutable dependencies, no protection can be bypassed or silently skipped, and only verified artifacts are published or deployed.

**Decision doc:** `docs/ci-cd.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** dependency advisories, Renovate proposals, SBOM and attestation generation → SUP · image content, Dockerfile, image scanning → PLAT · post-deploy verification content, rollback procedure, monitors → OPS · timeout/retry semantics inside the app → REL · changelog readability, contribution docs → DOCS · `SECURITY.md`, private vulnerability reporting → SEC · CI test infrastructure (flakiness, browser matrix) → TEST · agent guideline files → AGENT

## Contents

- [1. Workflow hardening and trigger surface](#1-workflow-hardening-and-trigger-surface)
- [2. CI completeness](#2-ci-completeness)
- [3. Rulesets and repository governance](#3-rulesets-and-repository-governance)
- [4. Release engineering](#4-release-engineering)
- [5. Hooks and commit, branch and PR-title enforcement](#5-hooks-and-commit-branch-and-pr-title-enforcement)
- [6. Deploy safety and credentials](#6-deploy-safety-and-credentials)
- [7. Schemas package publication](#7-schemas-package-publication)
- [8. Renovate and automation alignment](#8-renovate-and-automation-alignment)
- [9. Repository script quality gates](#9-repository-script-quality-gates)
- [Sources](#sources)

## 1. Workflow hardening and trigger surface

- **[CICD-REMOTE-ACTION-SHA-PINNING] Remote action references pin immutable commit SHAs** — No remote action reference uses a tag or branch instead of a full-length commit SHA with a visible version annotation; local repository action references are exempt.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/*.yml`, `.github/actions/*/action.yml` · Src: [1], [4], [6]
- **[CICD-WORKFLOW-DEFAULT-TOKEN-READ-ONLY] Default workflow token permissions are read-only** — Every workflow limits its default token permissions to read-only repository content or none, so no job inherits a write-capable default scope.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/*.yml` · Src: [1], [4], [7]
- **[CICD-PRIVILEGED-WORKFLOW-TRIGGER-FORBIDDEN] No privileged pull-request or issue-comment triggers** — No workflow uses `pull_request_target` or `issue_comment`, pull-request automation runs on `pull_request` with a read-only fork token, and a `workflow_run` trigger exists only with a documented reason and checks out the trusted default branch, never the triggering pull-request head.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `.github/workflows/*.yml` · Src: [1], [4], [7], project: docs/ci-cd.md
- **[CICD-WORKFLOW-EXPRESSION-INJECTION-GUARD] No expression injection in workflow run steps** — No run step body or inline script action interpolates untrusted event, input or step-output expressions directly into executed code; such values flow through environment variables and are referenced as quoted shell variables.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/*.yml`, `.github/actions/*/action.yml` · Src: [4], [7]
- **[CICD-JOB-BOUNDED-TIMEOUT] Every job declares a bounded timeout** — Every job that runs steps declares a bounded execution timeout; jobs that only invoke a reusable workflow rely on the callee's job timeouts.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/*.yml` · Src: [7]
- **[CICD-SUPERSEDED-PULL-REQUEST-CONCURRENCY-CANCEL] Superseded pull-request runs are cancelled** — Every pull-request-triggered workflow cancels superseded runs of the same workflow and pull request, so obsolete pushes stop consuming runner capacity.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/*.yml` · Src: [7], [15]

## 2. CI completeness

- **[CICD-PULL-REQUEST-CI-QUALITY-GATES] Pull-request CI runs every documented quality gate** — Pull-request CI runs every documented repository quality gate and required validation job for changes targeting the protected branches, each in a merge-blocking job.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/build.yml`, `.github/actions/*/action.yml`, `AGENTS.md` · Src: [8], project: AGENTS.md
- **[CICD-QUALITY-GATE-SILENT-FAIL-FORBIDDEN] No quality gate can fail silently** — No quality-gate step is made non-fatal through soft-fail settings, command-level error suppression or a disabled shell error mode; a failed gate always fails its job.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/actions/*/action.yml`, `.github/workflows/*.yml` · Src: [1], project: AGENTS.md
- **[CICD-CI-PINNED-TOOLCHAIN-LOCKFILE] CI uses the repository's pinned toolchain and lockfile** — CI installs the repository runtime and package-manager versions from their single version sources and installs dependencies strictly from the committed lockfile without modifying it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/install-project/action.yml`, `configs/node/.node-version` · Src: [8], project: AGENTS.md
- **[CICD-AUTOMATION-REFERENCED-SCRIPT-EXISTS] Every script referenced by automation exists** — Every package script and repository script path invoked by workflows, composite actions and hooks exists in the project script manifest or on disk.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/*/action.yml`, `.github/workflows/*.yml`, `.husky/*`, `package.json`, `scripts/**/*.sh`, `scripts/**/*.ts` · Src: [8], project: AGENTS.md
- **[CICD-STATIC-SECURITY-ANALYSIS-PULL-REQUEST-RELEASE] Static security analysis covers pull requests and releases** — Static code security analysis runs on every pull request and on every push to the release branch, and write access to security findings is scoped to that analysis job only.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/build.yml`, `.github/workflows/release-creation.yml`, `.github/actions/code-ql/action.yml` · Src: [2], [8]

## 3. Rulesets and repository governance

- **[CICD-PROTECTED-BRANCH-PUSH-DELETION-BLOCK] Protected branches block deletion, force pushes and direct pushes** — Active branch rulesets protect the integration and release branches against deletion, non-fast-forward updates and direct pushes.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [2], [5]
- **[CICD-REQUIRED-STATUS-CHECKS-MERGE-JOBS] Required status checks match merge-blocking jobs** — The protected-branch rulesets require every merge-blocking validation job of the pull-request workflow, enable strict up-to-date required checks, and reference no renamed or deleted check.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [5]
- **[CICD-REVIEW-PROTECTION-ENFORCED-EXCEPTION-DOCUMENTED] Review protection is enforced or its exception is documented** — Pull-request review protection requires an approving review with stale-approval dismissal, unresolved-thread blocking and last-push approval, or the documented solo-maintainer exception records a revisit trigger. Under the exception, stale-approval dismissal and unresolved-thread blocking stay active, and last-push approval is enabled only alongside a positive required approval count.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [5], project: docs/ci-cd.md
- **[CICD-RULESET-BYPASS-ACTORS-FORBIDDEN] No branch ruleset allows bypass actors** — Every active branch ruleset has an empty bypass list, so no actor is exempt from its protections.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [5]
- **[CICD-RELEASE-BRANCH-SOURCE-INTEGRATION-ENFORCED] Release branch rejects non-integration pull requests** — The release-branch protection workflow fails every pull request whose head is not the integration branch, and no workflow merges into the release branch from another branch.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/protect-main-branch.yml` · Src: [2], project: docs/ci-cd.md
- **[CICD-CODEOWNERS-CONFIG-VALIDATION-CLEAN] Code ownership configuration has no validation errors** — The repository code ownership configuration reports no validation errors.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [11]
- **[CICD-CONTRIBUTION-TEMPLATES-ENFORCED-REQUIREMENTS] Contribution templates cover the enforced requirements** — Issue and pull-request templates exist, and the pull-request checklist requires the branch-name convention, a Conventional Commits title and the local quality gates before opening.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/**`, `.github/CONTRIBUTING.md` · Src: [8], [12]

## 4. Release engineering

- **[CICD-RELEASE-AUTOMATION-BRANCH-WORKFLOW-MATCH] Release automation branches match release workflows** — Release automation configures only branches that run a release, preview or changelog workflow, and every release invocation resolves the shared root configuration (verified: semantic-release 26.0.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `release.config.ts`, `configs/semantic-release/**`, `.github/workflows/release-creation.yml`, `.github/workflows/upsert-pr-release.yml`, `.github/workflows/prepare-release.yml`, `.github/actions/compute-release-changelog/action.yml` · Src: [13]
- **[CICD-RELEASE-PUBLICATION-BRANCH-SCOPED] Release publication runs only from the release branch** — The release publication job runs only on pushes to the release branch, checks out without persisted credentials and authenticates through a dedicated release token.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/release-creation.yml` · Src: [1], [8]
- **[CICD-COMMIT-TYPE-SEMVER-INCREMENT-POLICY] Commit types map to documented semantic version increments** — Commit types map to semantic version increments according to the documented release-rule policy, preserving standard feature, fix and breaking-change precedence.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/semantic-release/**` · Src: [9], [10], [13], project: docs/ci-cd.md
- **[CICD-RELEASE-VERSION-CHANGELOG-PRETAG-COMMIT] Release version and changelog are committed before tagging** — The release version and generated changelog are committed on the integration branch before the release pull request merges, so the release pull request, tag and changelog heading name the same version; the release branch run publishes the tag and release without pushing a release commit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/semantic-release/**`, `.github/workflows/upsert-pr-release.yml`, `.github/workflows/prepare-release.yml`, `scripts/release/prepare-release-commit.sh`, `CHANGELOG.md` · Src: [10], [13]
- **[CICD-RELEASE-COMMIT-INTEGRATION-BRANCH-ORIGIN] Release commits originate on the integration branch** — The release version commit originates on the integration branch, reaches the release branch only through the release pull request, and the release branch is synced back to the integration branch without direct pushes so release tags stay reachable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/prepare-release.yml`, `.github/workflows/upsert-pr-release.yml`, `.github/workflows/release-creation.yml` · Src: [1], [10], project: docs/ci-cd.md
- **[CICD-RELEASE-PROCESS-FULLY-DOCUMENTED] Release process is documented end to end** — The release process is documented end to end from Conventional commit through release pull request, release publication, image build and production deploy, including the branch rules and release authority.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/ci-cd.md`, `docs/release.md`, `.github/CONTRIBUTING.md` · Src: [8], [12], project: docs/ci-cd.md

## 5. Hooks and commit, branch and PR-title enforcement

- **[CICD-COMMIT-MESSAGE-HOOK-VALIDATION] Commit messages are validated at commit time** — The commit-message hook validates the edited message against the configured Conventional Commits rules.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.husky/*`, `configs/commitlint/**` · Src: [10], [14]
- **[CICD-PRECOMMIT-HOOK-LOCAL-GATES] Pre-commit hook runs the documented local gates** — The pre-commit hook executes the documented local gate sequence in order through the same scripts CI runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.husky/*`, `configs/lint-staged/**`, `package.json` · Src: [8], project: AGENTS.md
- **[CICD-HOOK-INSTALL-OUTSIDE-CI-PROTECTED] Hooks are installed outside CI and never bypassed** — The hooks are installed by the post-install setup outside CI, an environment guard prevents installation in CI, and no repository path bypasses them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/setup/post-install-prepare.sh`, `package.json` · Src: [8], project: AGENTS.md
- **[CICD-PULL-REQUEST-CI-HOOK-RULES] Pull-request CI re-enforces the hook rules** — Pull-request CI re-enforces the hook rules: the pull-request title is validated against Conventional Commits across every title lifecycle event, and branch-name validation remains available for pull-request heads.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/lint-pr-name-into-develop.yml`, `configs/validate-branch-name/**` · Src: [10], [14], project: AGENTS.md
- **[CICD-COMMIT-TYPE-ENFORCEMENT-PARITY] Allowed commit types agree across every enforcement point** — The allowed commit types are identical across commit-message validation, pull-request title validation, branch-name validation, review automation and release rules; no type is accepted in one place and rejected in another (verified: @commitlint/config-conventional 21.2.4).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/commitlint/**`, `configs/validate-branch-name/**`, `configs/semantic-release/**`, `.github/workflows/lint-pr-name-into-develop.yml`, `.coderabbit.yaml` · Src: [10], [14]

## 6. Deploy safety and credentials

- **[CICD-STEP-SCOPED-SECRET-INJECTION] Secrets are scoped to the step that consumes them** — Secrets are injected only into the step that consumes them, never at workflow or job scope where unrelated or third-party steps receive them; reusable-workflow calls pass an explicit secrets map rather than inheriting all secrets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml` · Src: [1], [4], [7]
- **[CICD-PULL-REQUEST-PRODUCTION-CREDENTIAL-FREE] Pull-request jobs receive no production credentials** — Pull-request-triggered jobs receive no production credentials or production host targets; production secrets are reachable only from integration or release push jobs or environment-gated jobs.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/build.yml` · Src: [1], [4]
- **[CICD-DEPLOY-ENV-GATES-BROKER-DISPATCH] Deploy jobs use environment gates and broker dispatch** — Staging and production deploy jobs declare their matching documented GitHub environment gate and pass the broker's documented deployment inputs through environment variables, while holding no host credential or server target.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/ci/service-deploy/dispatch-service-deploy.sh` · Src: [4], [16], project: docs/ci-cd.md
- **[CICD-DEPLOY-BROKER-ONLY-NO-HOST-CREDENTIALS] Deploy path is broker-only without app VPS credentials** — No application workflow opens an SSH session or holds any deployment-host credential or host-key trust entry; every deploy job delegates the deployment to the central broker, which alone holds host credentials.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `.github/workflows/deploy-*.yml`, `scripts/ci/service-deploy/dispatch-service-deploy.sh`, `.github/actions/create-shepherd-token/**` · Src: [1], [4], project: docs/ci-cd.md
- **[CICD-DEPLOY-APP-KEY-MATERIAL-CONTAINED] Deploy App key material confined to token minting** — The deployment App private key is never written to a file, echoed or exported to shell steps, and every installation token minted from it is bound only to the steps that consume it and revoked at job end.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `.github/actions/create-shepherd-token/action.yml` · Src: [1], [4], project: docs/ci-cd.md
- **[CICD-REGISTRY-CREDENTIAL-IMAGE-REPOSITORY-SCOPE] Registry credentials are scoped to the image repository** — The CI registry credential is an access token scoped to the published image repository rather than an account password, and the deployment host uses only a pull-only credential.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [4]

## 7. Schemas package publication

- **[CICD-SCHEMAS-PUBLICATION-PATH-BRANCH-SCOPED] Schemas publication is path-filtered and branch-scoped** — Schemas package publication runs only for documented source changes on the integration and release branches, selects the documented distribution channel per branch and requires an explicit channel on manual dispatch.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/publish-schemas-package.yml` · Src: [17], project: docs/ci-cd.md
- **[CICD-SCHEMAS-PUBLICATION-PROVENANCE-EXISTING-VERSION-SKIP] Schemas publication proves provenance and skips existing versions** — Schemas publication attaches provenance through a job-scoped OIDC identity token and skips a version that already exists on the registry instead of republishing it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/publish-schemas-package.yml` · Src: [3], [17]
- **[CICD-SCHEMAS-CHANGESET-VERSION-BUMP-POLICY] Schemas version bumps follow the documented changeset policy** — The schemas package follows the documented changeset and version-bump policy: the package version is never edited by hand, and pending changesets determine every release.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/package.json`, `AGENTS.md` · Src: [9], project: AGENTS.md

## 8. Renovate and automation alignment

- **[CICD-RENOVATE-PIN-DIGEST-RELEASE-AGE-FLOOR] Dependency update automation maintains pins under the release-age floor** — Dependency update automation keeps every action pin current with digest pinning, delays upgrades until the documented release-age floor, bases update pull requests on the integration branch and runs the standard pull-request pipeline.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json` · Src: [6], project: docs/ci-cd.md
- **[CICD-AUTOMATION-TRUST-ACTOR-SPOOF-GUARD] Automation trust checks cannot be spoofed through the actor** — Conditions that skip or trust automation identity inspect the pull-request author login or an application identity, never the workflow actor, so a spoofed actor cannot bypass or trigger trust.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/build.yml` · Src: [7]
- **[CICD-PIPELINE-LOGIC-DELEGATES-REPOSITORY-SCRIPTS] Long or embedded pipeline logic delegates to repository scripts** — Workflow and composite-action run blocks that exceed the documented length or embed a heredoc or multi-line inline program delegate to a repository script; a single-line value extraction remains permitted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml`, `.github/actions/*/action.yml`, `scripts/ci/**`, `scripts/checks/**` · Src: [8], project: docs/architecture.md

## 9. Repository script quality gates

- **[CICD-SHELL-SCRIPT-LINT-CI-SCOPED-SUPPRESSIONS] Tracked shell scripts are linted in CI with scoped suppressions** — Shell script static analysis runs in the lint job over every tracked shell script with sourced-file following and passes; the lint configuration contains only supported directives, and each intentional suppression is scoped with a reason.
  Evidence: `command` · Diff: ✗ · Severity: medium · Look: `scripts/**/*.sh`, `.shellcheckrc`, `.github/actions/lint/action.yml`, `package.json` · Src: [18], [19], project: docs/scripts.md
- **[CICD-SCRIPT-CONVENTION-LINT-PRECOMMIT-ENFORCEMENT] Script conventions are enforced in lint and pre-commit** — The repository script-convention check enforces the documented layout, header and colocation conventions and every script path referenced by package scripts, workflows, composite actions and container builds; it runs in lint and in pre-commit when scripts or the package manifest are staged.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `.husky/pre-commit`, `scripts/checks/conventions/**`, `.github/actions/lint/action.yml` · Src: project: docs/scripts.md, project: scripts/README.md, project: AGENTS.md

## Sources

[1] OWASP Top 10 CI/CD Security Risks (CICD-SEC-1…10) — https://owasp.org/www-project-top-10-ci-cd-security-risks/ — fetched 2026-11-04 (live page)
[2] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-11-04 (main branch)
[3] SLSA v1.2 Build track basics (L0–L3) — https://slsa.dev/spec/v1.2/build-track-basics — fetched 2026-11-04 (SLSA v1.2)
[4] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-11-04 (live docs)
[5] GitHub Docs: About rulesets — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets — fetched 2026-11-04 (live docs)
[6] Renovate: GitHub Actions manager — https://docs.renovatebot.com/modules/manager/github-actions/ — fetched 2026-11-04 (live docs)
[7] zizmor: Audit Rules — https://docs.zizmor.sh/audits/ — fetched 2026-11-04 (live docs)
[8] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
[9] Semantic Versioning 2.0.0 — https://semver.org/ — fetched 2026-11-04 (SemVer 2.0.0)
[10] Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/ — fetched 2026-11-04 (v1.0.0)
[11] GitHub Docs: About code owners — https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners — fetched 2026-11-04 (live docs)
[12] Google SRE book, Appendix E: Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-11-04 (book text 2017)
[13] semantic-release: Configuration — https://semantic-release.gitbook.io/semantic-release/usage/configuration — fetched 2026-11-04 (semantic-release 25.0.9 installed)
[14] commitlint: @commitlint/config-conventional README — https://github.com/conventional-changelog/commitlint/blob/master/%40commitlint/config-conventional/README.md — fetched 2026-11-04 (@commitlint/config-conventional 21.2.4 installed)
[15] GitHub Docs: Control the concurrency of workflows and jobs — https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency — fetched 2026-11-04 (live docs)
[16] GitHub Docs: Deployments and environments — https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments — fetched 2026-11-04 (live docs)
[17] npm Docs: Generating provenance statements — https://docs.npmjs.com/generating-provenance-statements — fetched 2026-11-04 (live docs)
[18] ShellCheck — manual and directive reference: https://github.com/koalaman/shellcheck/blob/master/shellcheck.1.md — fetched 2026-12-06
[19] ShellCheck — Directive reference: https://www.shellcheck.net/wiki/Directive — fetched 2026-12-06
