# CICD — CI/CD, release & repository governance

Covers how code reaches production for this Nuxt 4 quiz game: the GitHub Actions workflows and composite actions, the pull-request quality gates documented in `AGENTS.md`, repository rulesets and code ownership, automated semantic versioning with the `develop` → `main` release flow, deployment to the staging and production servers through the central broker in `antoinezanardi/goat-it-infra`, CI efficiency, and the commit, branch-name and pull-request-title enforcement chain.

The professional bar is a pipeline that is hardened against supply-chain and injection attacks, blocks every merge and release on green gates, publishes only traceable and verifiable artifacts, and deploys through least-privilege, auditable credentials.

**Decision doc:** `docs/ci-cd.md` (section `## GOAT audit decisions`; it documents the release flow, required status checks, deployment environments and credential policy).
**Not in this category:** dependencies, package-manager install controls, Renovate, secret scanning, SBOM and attestation generation → SUP · image content, container build definition, image scanning → PLAT · post-deploy verification content, rollback procedure, monitors → OPS · changelog readability, contribution docs → DOCS · security policy file, private vulnerability reporting → SEC · CI test infrastructure (flakiness, browser matrix) → TEST · agent guideline files → AGENT. **Diff triggers:** see the category index in `audit/index.md`.
