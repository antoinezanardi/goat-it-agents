# CICD — CI/CD, release & repository governance

Covers how code reaches production for this Nuxt 4 quiz game: the GitHub Actions workflows and composite actions, the pull-request quality gates documented in `AGENTS.md`, repository rulesets and code ownership, automated semantic versioning with the `develop` → `main` release flow, deployment to the staging and production servers through the central broker in `antoinezanardi/goat-it-infra`, CI efficiency, and the commit, branch-name and pull-request-title enforcement chain.

The professional bar is a pipeline that is hardened against supply-chain and injection attacks, blocks every merge and release on green gates, publishes only traceable and verifiable artifacts, and deploys through least-privilege, auditable credentials.

**Decision doc:** `docs/ci-cd.md` (section `## GOAT audit decisions`; it documents the release flow, required status checks, deployment environments and credential policy).
**Not in this category:** dependencies, package-manager install controls, Renovate, secret scanning, SBOM and attestation generation → SUP · image content, container build definition, image scanning → PLAT · post-deploy verification content, rollback procedure, monitors → OPS · changelog readability, contribution docs → DOCS · security policy file, private vulnerability reporting → SEC · CI test infrastructure (flakiness, browser matrix) → TEST · agent guideline files → AGENT. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. CI completeness](#1-ci-completeness)
- [2. Deployment through the central broker](#2-deployment-through-the-central-broker)
- [3. Release engineering](#3-release-engineering)
- [4. Deploy safety and credentials](#4-deploy-safety-and-credentials)
- [5. Hooks and commit enforcement](#5-hooks-and-commit-enforcement)
- [Sources](#sources)

## 1. CI completeness

- **[CICD-SONAR-SAME-COMMIT-COVERAGE] Sonar analyses coverage from the same commit** — The static-analysis service reads the coverage report produced by the same workflow run through an artifact or job dependency, never a cache restored through a broad key prefix that can return another branch's coverage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/sonarcloud/action.yml`, `sonar-project.properties` · Src: [1], project: AGENTS.md

## 2. Deployment through the central broker

- **[CICD-DEPLOY-BROKER-ONLY-NO-HOST-CREDENTIALS] Deploy path is broker-only without application host credentials** — No application workflow opens an SSH session or holds any deployment-host credential or host-key trust entry; every deploy job delegates the deployment to the documented central broker, which alone holds host credentials.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `.github/workflows/deploy-*.yml`, `.github/actions/create-shepherd-token/**`, `scripts/dispatch-service-deploy.sh`, `docs/operations.md` · Src: [2], [3], [5], project: docs/operations.md
- **[CICD-DEPLOY-APP-KEY-MATERIAL-CONTAINED] Deploy application key material is confined to token minting** — The deployment application private key is never written to a file, echoed or exported to shell steps, and every installation token minted from it is bound only to the steps that consume it and revoked at job end.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `.github/actions/create-shepherd-token/action.yml` · Src: [2], [3], [5], project: docs/operations.md
- **[CICD-BROKER-DISPATCH-INPUTS-PASSED-SAFELY] Deployment dispatch inputs are passed safely** — Every deployment dispatch passes its documented inputs through environment variables and quoted arguments, with no workflow expression interpolated into a shell body, and fails before dispatch when a required input or token is missing.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/dispatch-service-deploy.sh` · Src: [1], project: docs/operations.md
- **[CICD-DEPLOY-IDENTITY-RESTRICTED] Host deploy identity is restricted** — The host identity used for deployments can execute only the audited deployment dispatcher and holds no interactive shell, repository credential or registry credential.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [2], [3], project: docs/operations.md

## 3. Release engineering

- **[CICD-RELEASE-BRANCH-SYNCED-BACK] Released state is synced back to the integration branch** — After a published release, the release workflow merges the release branch into the integration branch with a Conventional Commit message, so release tags stay reachable, and a merge conflict fails the job instead of forcing the push.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/release-creation.yml` · Src: [2], [4], project: .github/CONTRIBUTING.md
- **[CICD-RELEASE-CHAIN-DOCUMENTS-IMAGE-DEPLOY] The release documentation reaches the production deploy** — The release process is documented end to end from Conventional commit through release pull request, release publication, image build and production deploy, including the branch rules, the release authority and the rollback procedure link.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md` · Src: [6], [7], project: docs/ci-cd.md

## 4. Deploy safety and credentials

- **[CICD-ENVIRONMENT-PROTECTION-RULES] Deployment environments carry protection rules** — The production environment requires a reviewer or wait timer, restricts deployments to release tags and disallows administrator bypass, and the staging environment is restricted to the integration branch.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [5], project: docs/ci-cd.md
- **[CICD-DEPLOY-JOBS-USE-ENVIRONMENTS] Deploy jobs use deployment environment gates** — Every deploy job targets exactly one documented deployment environment and derives its public post-deploy probe configuration from that environment's documented contract.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `scripts/dispatch-service-deploy.sh`, `docs/operations.md` · Src: [3], [5], project: docs/operations.md
- **[CICD-DEPLOY-CREDENTIALS-SHORT-LIVED] Deployment credentials are short-lived** — Deployment dispatch and visibility use short-lived installation tokens minted per job and revoked at job end instead of long-lived stored host credentials.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [2], [3]

## 5. Hooks and commit enforcement

- **[CICD-PRECOMMIT-BRANCH-FIX-TYPECHECK-TESTS] The pre-commit hook covers the scoped local gates** — The pre-commit hook validates the branch name, fixes staged files, type-checks and runs the unit tests affected by the staged files, and the hooks are installed automatically outside CI.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.husky/*`, `configs/lint-staged/**`, `package.json` · Src: [6], project: .github/CONTRIBUTING.md

## Sources

[1] zizmor: Audit Rules — https://docs.zizmor.sh/audits/ — fetched 2026-10-31 (docs including v1.31 changes)
[2] OWASP Top 10 CI/CD Security Risks (CICD-SEC-1…10) — https://owasp.org/www-project-top-10-ci-cd-security-risks/ — fetched 2026-11-04 (live page)
[3] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-11-04 (live docs)
[4] Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/ — fetched 2026-11-04 (v1.0.0)
[5] GitHub Docs: Deployments and environments — https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments — fetched 2026-11-04 (live docs)
[6] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (live criteria)
[7] Google SRE book, Appendix E: Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (book text 2017)
