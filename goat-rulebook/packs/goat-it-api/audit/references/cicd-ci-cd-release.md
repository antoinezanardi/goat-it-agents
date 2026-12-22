# CICD — CI/CD, release & repository governance

Scope: how code reaches production for this API repository — workflow hardening and trigger safety, continuous-integration completeness and gate enforcement, repository rulesets and governance, release engineering and semantic versioning discipline, commit, branch and pull-request policy enforcement, deployment credential safety, package publication, dependency automation alignment and repository script quality gates.

The professional bar: every quality gate is enforced on the path to merge and release, automation runs with least privilege and immutable dependencies, no protection can be bypassed or silently skipped, and only verified artifacts are published or deployed.

**Decision doc:** `docs/ci-cd.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** dependency advisories, Renovate proposals, SBOM and attestation generation → SUP · image content, Dockerfile, image scanning → PLAT · post-deploy verification content, rollback procedure, monitors → OPS · timeout/retry semantics inside the app → REL · changelog readability, contribution docs → DOCS · `SECURITY.md`, private vulnerability reporting → SEC · CI test infrastructure (flakiness, browser matrix) → TEST · agent guideline files → AGENT

## Contents

- [1. Schemas package publication](#1-schemas-package-publication)
- [2. Deployment through the central broker](#2-deployment-through-the-central-broker)
- [3. Release engineering](#3-release-engineering)
- [4. Deploy safety and credentials](#4-deploy-safety-and-credentials)
- [5. Rulesets and repository governance](#5-rulesets-and-repository-governance)
- [Sources](#sources)

## 1. Schemas package publication

- **[CICD-SCHEMAS-PUBLICATION-PATH-BRANCH-SCOPED] Schemas publication is path-filtered and branch-scoped** — Schemas package publication runs only for documented source changes on the integration and release branches, selects the documented distribution channel per branch and requires an explicit channel on manual dispatch.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/publish-schemas-package.yml` · Src: [1], project: docs/ci-cd.md
- **[CICD-SCHEMAS-PUBLICATION-EXISTING-VERSION-SKIP] Schemas publication skips existing versions** — Schemas publication skips a version that already exists on the registry instead of republishing it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/publish-schemas-package.yml` · Src: [2], [1]
- **[CICD-SCHEMAS-CHANGESET-VERSION-BUMP-POLICY] Schemas version bumps follow the documented changeset policy** — The schemas package follows the documented changeset and version-bump policy: the package version is never edited by hand, and pending changesets determine every release.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/package.json`, `AGENTS.md` · Src: [3], project: AGENTS.md

## 2. Deployment through the central broker

- **[CICD-DEPLOY-BROKER-ONLY-NO-HOST-CREDENTIALS] Deploy path is broker-only without application host credentials** — No application workflow opens an SSH session or holds any deployment-host credential or host-key trust entry or server target; every deploy job delegates the deployment to the documented central broker, which alone holds host credentials.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `.github/workflows/deploy-*.yml`, `scripts/ci/service-deploy/dispatch-service-deploy.sh`, `.github/actions/create-shepherd-token/**` · Src: [4], [5], project: docs/ci-cd.md
- **[CICD-DEPLOY-APP-KEY-MATERIAL-CONTAINED] Deploy application key material is confined to token minting** — The deployment application private key is never written to a file, echoed or exported to shell steps, and every installation token minted from it is bound only to the steps that consume it and revoked at job end.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `.github/actions/create-shepherd-token/action.yml` · Src: [4], [5], project: docs/ci-cd.md
- **[CICD-BROKER-DISPATCH-INPUTS-PASSED-SAFELY] Deployment dispatch inputs are passed safely** — Every deployment dispatch passes its documented inputs through environment variables and quoted arguments, with no workflow expression interpolated into a shell body, and fails before dispatch when a required input or token is missing.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/ci/service-deploy/dispatch-service-deploy.sh` · Src: [6], project: docs/ci-cd.md
- **[CICD-DEPLOY-IDENTITY-RESTRICTED] Host deploy identity is restricted** — The host identity used for deployments can execute only the audited deployment dispatcher and holds no interactive shell, repository credential or registry credential.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [4], [5], project: docs/operations.md

## 3. Release engineering

- **[CICD-RELEASE-BRANCH-SOURCE-INTEGRATION-ENFORCED] Release branch rejects non-integration pull requests** — The release-branch protection workflow fails every pull request into the release branch whose head is not the integration branch, and no workflow merges into the release branch from another branch.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/protect-main-branch.yml` · Src: [7], project: docs/ci-cd.md
- **[CICD-RELEASE-COMMIT-INTEGRATION-BRANCH-ORIGIN] Release commits originate on the integration branch** — The release version commit originates on the integration branch and reaches the release branch only through the release pull request.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/prepare-release.yml`, `.github/workflows/upsert-pr-release.yml`, `.github/workflows/release-creation.yml` · Src: [4], [8], project: docs/ci-cd.md
- **[CICD-RELEASE-BRANCH-SYNCED-BACK] Released state is synced back to the integration branch** — After each release, the release branch is synced back to the integration branch without direct pushes, so release tags stay reachable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/release-creation.yml`, `.github/workflows/prepare-release.yml`, `.github/workflows/upsert-pr-release.yml` · Src: [4], [8], project: docs/ci-cd.md
- **[CICD-RELEASE-CHAIN-DOCUMENTS-IMAGE-DEPLOY] The release documentation reaches the production deploy** — The release process is documented end to end from Conventional commit through release pull request, release publication, image build and production deploy, including the branch rules, the release authority and the rollback procedure link.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/ci-cd.md`, `docs/release.md`, `.github/CONTRIBUTING.md` · Src: [10], [11], project: docs/ci-cd.md

## 4. Deploy safety and credentials

- **[CICD-DEPLOY-JOBS-USE-ENVIRONMENTS] Deploy jobs use deployment environment gates** — Staging and production deploy jobs declare their matching documented GitHub environment gate and derive their public post-deploy probe configuration from that environment's documented contract.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/ci/service-deploy/dispatch-service-deploy.sh` · Src: [5], [9], project: docs/ci-cd.md

## 5. Rulesets and repository governance

- **[CICD-CONTRIBUTION-TEMPLATES-ENFORCED-REQUIREMENTS] Contribution templates cover the enforced requirements** — Issue and pull-request templates exist, and the pull-request checklist requires the branch-name convention, a Conventional Commits title and the local quality gates before opening.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/**`, `.github/CONTRIBUTING.md` · Src: [10], [11]

## Sources

[1] npm Docs: Generating provenance statements — https://docs.npmjs.com/generating-provenance-statements — fetched 2026-11-04 (live docs)
[2] SLSA v1.2 Build track basics (L0–L3) — https://slsa.dev/spec/v1.2/build-track-basics — fetched 2026-11-04 (SLSA v1.2)
[3] Semantic Versioning 2.0.0 — https://semver.org/ — fetched 2026-11-04 (SemVer 2.0.0)
[4] OWASP Top 10 CI/CD Security Risks (CICD-SEC-1…10) — https://owasp.org/www-project-top-10-ci-cd-security-risks/ — fetched 2026-11-04 (live page)
[5] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-11-04 (live docs)
[6] zizmor: Audit Rules — https://docs.zizmor.sh/audits/ — fetched 2026-10-31 (docs including v1.31 changes)
[7] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-11-04 (main branch)
[8] Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/ — fetched 2026-11-04 (v1.0.0)
[9] GitHub Docs: Deployments and environments — https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments — fetched 2026-11-04 (live docs)
[10] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
[11] Google SRE book, Appendix E: Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-11-04 (book text 2017)
