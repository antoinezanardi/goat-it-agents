# CICD — CI/CD, release & repository governance

Covers how code reaches production for this Nuxt 4 quiz game: the GitHub Actions workflows and composite actions, the pull-request quality gates documented in `AGENTS.md`, repository rulesets and code ownership, automated semantic versioning with the `develop` → `main` release flow, deployment to the staging and production servers through the central broker in `antoinezanardi/goat-it-infra`, CI efficiency, and the commit, branch-name and pull-request-title enforcement chain.

The professional bar is a pipeline that is hardened against supply-chain and injection attacks, blocks every merge and release on green gates, publishes only traceable and verifiable artifacts, and deploys through least-privilege, auditable credentials.

**Decision doc:** `docs/ci-cd.md` (section `## GOAT audit decisions`; it documents the release flow, required status checks, deployment environments and credential policy).
**Not in this category:** dependencies, package-manager install controls, Renovate, secret scanning, SBOM and attestation generation → SUP · image content, container build definition, image scanning → PLAT · post-deploy verification content, rollback procedure, monitors → OPS · changelog readability, contribution docs → DOCS · security policy file, private vulnerability reporting → SEC · CI test infrastructure (flakiness, browser matrix) → TEST · agent guideline files → AGENT. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Workflow hardening](#1-workflow-hardening)
- [2. CI completeness](#2-ci-completeness)
- [3. Rulesets and CODEOWNERS](#3-rulesets-and-codeowners)
- [4. Release engineering](#4-release-engineering)
- [5. Deploy safety and credentials](#5-deploy-safety-and-credentials)
- [6. CI efficiency](#6-ci-efficiency)
- [7. Hooks and commit, branch and PR-title enforcement](#7-hooks-and-commit-branch-and-pr-title-enforcement)
- [Sources](#sources)

## 1. Workflow hardening

- **[CICD-ACTIONS-PINNED-FULL-SHA] Actions pinned to full commit SHAs** — Every remote action reference in workflows and composite actions, including sub-path actions, resolves to a full 40-hex commit SHA annotated with a version comment; only local references are exempt and no tag or branch ref remains.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/*.yml`, `.github/actions/*/action.yml` · Src: [2], [4], [7]
- **[CICD-TOP-LEVEL-PERMISSIONS-READ-ONLY] Read-only top-level permissions** — Every workflow declares a top-level permissions block that is empty or limited to read access on repository contents, so no job inherits the repository default token scope.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/*.yml` · Src: [2], [4], [8]
- **[CICD-WRITE-SCOPES-JOB-LEVEL] Write scopes granted per job** — Every write permission is granted at job level only on the jobs that call the matching API; no workflow grants write access at workflow level or uses a blanket write-all scope.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml` · Src: [4], [8]
- **[CICD-DEFAULT-TOKEN-READ-ONLY] Read-only default workflow token** — The repository setting for the default workflow token is read-only and workflows cannot approve pull-request reviews.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [4]
- **[CICD-NO-DANGEROUS-TRIGGERS] No dangerous triggers** — No workflow uses the `pull_request_target` or `issue_comment` triggers, pull-request automation runs on `pull_request`, and any `workflow_run` trigger carries a documented reason and checks out only the trusted default branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `.github/workflows/*.yml` · Src: [2], [4], [8]
- **[CICD-NO-TEMPLATE-INJECTION] No template injection in run steps** — No shell or script step in a workflow or composite action interpolates event-controlled or input-controlled expressions directly; values reach the step through environment variables and are used as quoted shell variables.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/*.yml`, `.github/actions/*/action.yml` · Src: [4], [8]
- **[CICD-CHECKOUT-CREDENTIALS-NOT-PERSISTED] Checkout credentials not persisted** — Every checkout step disables credential persistence, except in a job that pushes to the repository, where persistence or an explicit token is set deliberately.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml` · Src: [4], [8]
- **[CICD-SECRETS-STEP-SCOPED] Secrets scoped to the consuming step** — Every secret is set only on the step that uses it, never in workflow-level or job-level environment blocks, and reusable-workflow calls pass an explicit secrets map instead of inheriting all secrets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml` · Src: [1], [4], [8]
- **[CICD-NO-PRODUCTION-SECRETS-IN-PR] No production credentials in pull-request jobs** — Jobs triggered by `pull_request` never receive production secrets; pull-request builds use staging or sandbox values, and production secrets are reachable only from release workflows or a protected production environment.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/build.yml` · Src: [1], [4]
- **[CICD-PERSONAL-TOKENS-MINIMIZED] Personal access tokens minimized** — Every personal access token is fine-grained, limited to a single repository, expiring and restricted to the scopes its job needs, and the built-in workflow token is used wherever it suffices.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [4]
- **[CICD-RELEASE-CONTENT-CACHE-ISOLATED] Release content isolated from caches** — Workflows that publish or write repository state never feed cache-restored files into release content, pull-request bodies or images, and the caches they restore cannot be seeded by pull-request runs.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/upsert-pr-release.yml`, `.github/workflows/release-creation.yml` · Src: [8]
- **[CICD-ARTIFACTS-RUN-SCOPED-SHORT-LIVED] Run-scoped, short-lived artifacts** — Every artifact exchanged between jobs carries a run-and-attempt scope in its name, expires within the documented retention limit, and its consumer fails on a missing or duplicate artifact.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/build.yml`, `.github/workflows/docker-build-and-push.yml` · Src: [8], project: docs/ci-cd.md
- **[CICD-BOT-CONDITIONS-NOT-SPOOFABLE] Bot conditions not spoofable** — Every condition that skips or trusts a bot tests the pull-request author login or an app identifier, never the triggering actor.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/build.yml` · Src: [8]
- **[CICD-THIRD-PARTY-ACTIONS-VETTED] Third-party actions vetted** — Every action not owned by GitHub is maintained and not archived, and receives only the token it needs.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1], [2]
- **[CICD-WORKFLOW-LINT-SECURITY-AUDIT] Workflow lint and security audit in CI** — A pull-request job runs both a workflow linter and a workflow security auditor over all workflow and composite-action definitions and fails on any finding.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/build.yml` · Src: [8]
- **[CICD-JOBS-HAVE-TIMEOUT] Every job has a timeout** — Every job that runs steps declares a timeout; jobs that only call a reusable workflow rely on the callee's job timeouts.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/*.yml` · Src: [8]

## 2. CI completeness

- **[CICD-PR-CI-RUNS-QUALITY-GATES] PR CI runs every AGENTS.md quality gate** — Pull requests to the integration and release branches run the CI equivalent of every quality gate listed in `AGENTS.md`, each in a job that blocks the merge.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/build.yml`, `.github/actions/*/action.yml`, `AGENTS.md` · Src: [9], project: AGENTS.md
- **[CICD-GATE-FAILURES-FAIL-JOB] Gate failures fail the job** — No gate step is neutralized by an error-ignoring construct unless a later step of the same job exits non-zero on that step's failure outcome.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/actions/*/action.yml`, `.github/workflows/*.yml` · Src: [1], project: AGENTS.md
- **[CICD-CODEQL-PR-AND-MAIN] CodeQL on every PR and on main** — CodeQL analysis of the project languages runs on every pull request to the integration and release branches and on every push to the release branch, with security-event write access granted only to that job.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/build.yml`, `.github/workflows/release-creation.yml`, `.github/actions/code-ql/action.yml` · Src: [2], [9]
- **[CICD-SCHEDULED-CI-RUN] Scheduled CI run** — A scheduled trigger at least weekly runs code scanning and the build, lint and test gates against the default branch, so analysis-rule updates and toolchain drift surface without pull-request activity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml` · Src: [2], [9]
- **[CICD-CI-SCRIPTS-EXIST] Scripts referenced by CI exist** — Every package script and repository script invoked from workflows, composite actions and Git hooks exists in the package manifest or on disk.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/*/action.yml`, `.github/workflows/*.yml`, `.husky/*`, `package.json` · Src: project: AGENTS.md
- **[CICD-SONAR-SAME-COMMIT-COVERAGE] Sonar analyses coverage from the same commit** — The static-analysis service reads the coverage report produced by the same workflow run through an artifact or job dependency, never a cache restored through a broad key prefix that can return another branch's coverage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/sonarcloud/action.yml`, `sonar-project.properties` · Src: [8], project: AGENTS.md

## 3. Rulesets and CODEOWNERS

- **[CICD-RULESETS-PROTECT-BRANCHES] Rulesets protect main and develop** — Active branch rulesets on the release and integration branches block deletion and non-fast-forward pushes and require a pull request, since anyone able to push to a release branch can publish a release.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [2], [6], [14]
- **[CICD-REQUIRED-CHECKS-MATCH-JOBS] Required status checks match real jobs** — The rulesets require every blocking job of the documented pull-request pipeline with the strict up-to-date policy enabled, and no required context names a renamed or deleted job.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [2], [6], project: docs/ci-cd.md
- **[CICD-REQUIRED-REVIEW-ENFORCED] Required review enforced** — The rulesets require an approving review, code-owner review, dismissal of stale approvals on push and approval of the last push, and any single-maintainer exception is recorded as a decision.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [6]
- **[CICD-NO-RULESET-BYPASS-ACTORS] No ruleset bypass actors** — The bypass list of every branch ruleset is empty, because any bypass actor means protections are not enforced for administrators.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [6]
- **[CICD-SIGNED-COMMITS-REQUIRED] Signed commits required** — The rulesets on the release and integration branches require signed commits.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [6]
- **[CICD-CODEOWNERS-NO-ERRORS] CODEOWNERS has no errors** — The repository code-owners validation reports zero errors, because GitHub silently skips invalid lines.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [12]
- **[CICD-SENSITIVE-PATHS-OWNED] Sensitive paths have explicit owners** — The code-owners file assigns owners to workflow and action definitions, itself, container and dependency-policy files and release configuration, with these patterns placed after any catch-all because the last matching pattern wins.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/CODEOWNERS` · Src: [12]
- **[CICD-BUS-FACTOR-DOCUMENTED] Bus factor documented** — At least two people can approve pull requests and publish a release, or the single-maintainer situation and its continuity plan are recorded in a decision.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [9], [12], project: docs/ci-cd.md

## 4. Release engineering

- **[CICD-RELEASE-BRANCHES-MATCH-WORKFLOWS] Release branches match release workflows** — The release configuration lists only branches on which a workflow runs the release tool or a documented dry-run version preview, and the release step references that configuration (verified: semantic-release 25.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/semantic-release/**`, `.github/workflows/release-creation.yml`, `.github/workflows/upsert-pr-release.yml` · Src: [14]
- **[CICD-RELEASE-GATED-BY-GATES] Release gated by green gates** — The release job depends on the blocking quality jobs of the same run, so a failing release branch never publishes a tag, a GitHub Release or a production deploy.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/release-creation.yml` · Src: [1], [9]
- **[CICD-COMMIT-TYPES-MAP-SEMVER] Commit types map to SemVer** — The release rules map features to minor, fixes to patch and breaking changes, signalled by the documented Conventional Commits breaking-change markers, to major; any additional patch-releasing type is a documented choice.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/semantic-release/**` · Src: [10], [11], [14], project: docs/ci-cd.md
- **[CICD-TAG-EQUALS-MANIFEST-VERSION] Tag equals manifest version** — Every release tag follows the documented tag format, is strict and unique SemVer, equals the package manifest version of the tagged commit and the matching changelog heading, and has a GitHub Release (verified: semantic-release 25.0).
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [9], [10], [14], project: docs/ci-cd.md
- **[CICD-RELEASE-TAGS-PROTECTED] Release tags protected** — A tag ruleset restricts creation, update and deletion of release tags to the release automation identity.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [6], [9]
- **[CICD-MAIN-MERGED-BACK-DEVELOP] Main merged back into develop after release** — After a published release, the release workflow merges the release branch into the integration branch with a Conventional Commit message, and a merge conflict fails the job instead of forcing the push.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/release-creation.yml` · Src: [1], [11], project: .github/CONTRIBUTING.md
- **[CICD-RELEASE-PROCESS-DOCUMENTED] Release process documented end to end** — The documented release process describes the chain from Conventional commit to production deploy, states who may release and links the rollback procedure.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md` · Src: [9], [13], project: docs/ci-cd.md
- **[CICD-BUILD-PROVENANCE-SLSA-L3] Release images carry SLSA Build L3 provenance** — Every released image carries signed provenance generated by a hardened, isolated build platform that meets the SLSA Build L3 requirements, and the deploy verifies it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/docker-build-and-push.yml`, `.github/workflows/deploy-*.yml` · Src: [3], [5]

## 5. Deploy safety and credentials

- **[CICD-DEPLOY-JOBS-USE-ENVIRONMENTS] Deploy jobs use GitHub environments** — Every deploy job targets exactly one documented deployment environment and derives its public post-deploy probe configuration from that environment's documented contract.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/dispatch-service-deploy.sh`, `docs/operations.md` · Src: [4], [17], project: docs/operations.md
- **[CICD-ENVIRONMENT-PROTECTION-RULES] Environment protection rules** — The production environment requires a reviewer or wait timer, restricts deployments to release tags and disallows administrator bypass, and the staging environment is restricted to the integration branch.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [17], project: docs/ci-cd.md
- **[CICD-DEPLOY-BY-IMMUTABLE-DIGEST] Production deploys use immutable releases and record the digest** — Every production deploy is dispatched from an immutable release identifier and its resolved image digest is recorded in the deployment outcome; no production deploy dispatches a mutable tag.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/dispatch-service-deploy.sh`, `.github/actions/report-deployment/**`, `docs/operations.md` · Src: [1], [3], project: docs/operations.md
- **[CICD-PROVENANCE-VERIFIED-BEFORE-DEPLOY] Provenance verified before deploy** — When the image is attested, the deploy job verifies the attestation or signature of the digest and fails before dispatching the deployment broker if verification fails.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml` · Src: [3], [5]
- **[CICD-DEPLOY-BROKER-ONLY-NO-HOST-CREDENTIALS] Deploy path is broker-only without app VPS credentials** — No application workflow opens an SSH session or holds any deployment-host credential or host-key trust entry; every deploy job delegates the deployment to the central broker, which alone holds host credentials.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `.github/workflows/deploy-*.yml`, `.github/actions/create-shepherd-token/**`, `scripts/dispatch-service-deploy.sh`, `docs/operations.md` · Src: [4], [17], project: docs/operations.md
- **[CICD-BROKER-DISPATCH-INPUTS-PASSED-SAFELY] Broker dispatch inputs passed safely** — Every broker dispatch passes its documented deployment inputs through environment variables and quoted arguments, with no workflow expression interpolated into a shell body, and fails before dispatch when a required input or token is missing.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `scripts/dispatch-service-deploy.sh` · Src: [8], project: docs/operations.md
- **[CICD-DEPLOY-APP-KEY-MATERIAL-CONTAINED] Deploy App key material confined to token minting** — The deployment App private key is never written to a file, echoed or exported to shell steps, and every installation token minted from it is bound only to the steps that consume it and revoked at job end.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `.github/actions/create-shepherd-token/action.yml` · Src: [4], [17], project: docs/operations.md
- **[CICD-DEPLOY-IDENTITY-RESTRICTED] Broker host deploy identity is restricted** — The host deploy identity used by the central broker can execute only the audited deployment dispatcher and holds no interactive shell, repository credential or registry credential; application workflows hold no host credential.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [4], project: docs/operations.md
- **[CICD-DEPLOY-KEYS-ROTATED] Deploy credentials typed, scoped and rotated** — The deployment credentials used by the pipeline use modern key types, are scoped to their environment where applicable, and are rotated within the documented interval and immediately when an operator leaves.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1], [4], project: docs/ci-cd.md
- **[CICD-REGISTRY-CREDENTIALS-SCOPED] Scoped registry credentials** — The CI registry credential is an access token scoped to the image repository rather than an account password, and the deployment host uses only a pull-only credential.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [4]
- **[CICD-RELEASE-DEPLOY-SERIALIZED] Serialized release and deploy runs** — Release, release-PR and deploy workflows use a stable concurrency group per branch or environment that never falls back to a per-run identifier, and never cancel a running release or deploy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `.github/workflows/release-creation.yml`, `.github/workflows/upsert-pr-release.yml` · Src: [8], [16]
- **[CICD-DEPLOY-CREDENTIALS-SHORT-LIVED] Deployment credentials short-lived** — Deployment dispatch and visibility use short-lived installation tokens minted per job and revoked at job end instead of long-lived stored host credentials.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1], [4]

## 6. CI efficiency

- **[CICD-SUPERSEDED-PR-RUNS-CANCELLED] Superseded PR runs cancelled** — Every `pull_request`-triggered workflow declares a concurrency group per workflow and head ref with cancellation of in-progress runs enabled.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/*.yml` · Src: [8], [16]
- **[CICD-NO-DUPLICATE-CI-RUNS] No duplicate CI runs** — A commit runs each gate once per trigger: workflows sharing a trigger do not repeat the same job, and the release branch re-runs only the jobs whose outputs it consumes.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/*.yml` · Src: [16]

## 7. Hooks and commit, branch and PR-title enforcement

- **[CICD-COMMIT-MSG-HOOK-COMMITLINT] commit-msg hook runs commitlint** — The commit-message hook validates the edited message with the repository commitlint configuration, which extends the Conventional Commits preset (verified: @commitlint/config-conventional 21.2).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.husky/*`, `configs/commitlint/**` · Src: [11], [15]
- **[CICD-PRE-COMMIT-GATES-SCOPED] pre-commit gates installed and scoped** — The pre-commit hook validates the branch name, fixes staged files, type-checks and runs the unit tests affected by the staged files, and the hooks are installed automatically outside CI.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.husky/*`, `configs/lint-staged/**`, `package.json` · Src: [9], project: .github/CONTRIBUTING.md
- **[CICD-CI-REENFORCES-HOOK-RULES] CI re-enforces hook rules** — Because hook-skipping options bypass local hooks, a pull-request job validates the head branch name and the commit messages of the pull-request range.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/*.yml`, `configs/validate-branch-name/**` · Src: [11], [15], project: .github/CONTRIBUTING.md
- **[CICD-PR-TITLES-LINTED-ALL-TARGETS] PR titles linted on every merge target** — Pull-request titles are validated on every event that changes them for every base branch whose title becomes a commit header, including the header length limit of the commit preset (verified: @commitlint/config-conventional 21.2).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/lint-pr-name-into-develop.yml` · Src: [11], [15]
- **[CICD-COMMIT-TYPE-LIST-CONSISTENT] One commit-type list everywhere** — The allowed commit types are identical across the commitlint configuration, the PR-title validation, the branch-name pattern, the review-bot title requirement and the release rules, so no type is accepted in one place and rejected in another (verified: @commitlint/config-conventional 21.2).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/commitlint/**`, `configs/validate-branch-name/**`, `configs/semantic-release/**`, `.github/workflows/lint-pr-name-into-develop.yml`, `.coderabbit.yaml` · Src: [11], [15]

## Sources

[1] OWASP Top 10 CI/CD Security Risks (CICD-SEC-1…10) — https://owasp.org/www-project-top-10-ci-cd-security-risks/ — fetched 2026-10-31 (live page)
[2] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-10-31 (main branch)
[3] SLSA v1.2 Build track basics (L0–L3) — https://slsa.dev/spec/v1.2/build-track-basics — fetched 2026-10-31 (SLSA v1.2)
[4] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-10-31 (live docs)
[5] GitHub Docs: Using artifact attestations to establish provenance for builds — https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds — fetched 2026-10-31 (live docs)
[6] GitHub Docs: About rulesets — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets — fetched 2026-10-31 (live docs)
[7] Renovate: GitHub Actions manager — https://docs.renovatebot.com/modules/manager/github-actions/ — fetched 2026-10-31 (Renovate 44.x docs)
[8] zizmor: Audit Rules — https://docs.zizmor.sh/audits/ — fetched 2026-10-31 (docs including v1.31 changes)
[9] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (live criteria)
[10] Semantic Versioning 2.0.0 — https://semver.org/ — fetched 2026-10-31 (SemVer 2.0.0)
[11] Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/ — fetched 2026-10-31 (v1.0.0)
[12] GitHub Docs: About code owners — https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners — fetched 2026-10-31 (live docs)
[13] Google SRE book, Appendix E: Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (book text 2017)
[14] semantic-release: Configuration — https://semantic-release.gitbook.io/semantic-release/usage/configuration — fetched 2026-10-31 (semantic-release 25.0 installed; page superseded by semantic-release.org)
[15] commitlint: @commitlint/config-conventional README — https://github.com/conventional-changelog/commitlint/blob/master/%40commitlint/config-conventional/README.md — fetched 2026-10-31 (@commitlint/config-conventional 21.2 installed)
[16] GitHub Docs: Control the concurrency of workflows and jobs — https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency — fetched 2026-10-31 (live docs)
[17] GitHub Docs: Deployments and environments — https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments — fetched 2026-10-31 (live docs)
