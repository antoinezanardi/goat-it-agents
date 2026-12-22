# SUP — Supply chain & dependencies

Third-party code and automation that enter the Goat It API repository, its CI install, production image and published package: dependency inventory and freshness, vulnerability detection and response, install-time controls, lockfile and registry integrity, licences, automated update policy, published-package provenance, CI action pinning and sensitive-file hygiene. Every shipped runtime and published artifact is in scope, while the downstream clients keep their own supply chains.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** API keys, rate limiting, HTTP hardening → SEC · container image vulnerabilities, base-image digest, non-root user, ignore rules → PLAT · branch protection, release process, workflow permissions beyond action pinning → CICD · runtime timeouts, retries, cancellation → REL · alerting and log shipping → OPS

## Contents

- [1. Published package supply chain](#1-published-package-supply-chain)
- [Sources](#sources)

## 1. Published package supply chain

- **[SUP-PUBLISHED-PACKAGE-WORKSPACE-LOCKFILE] Workspace lockfile covers the published package** — The published package has no independent lockfile and resolves through the root workspace lockfile, so one frozen install covers the application and the package.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `packages/schemas/package.json`, `pnpm-workspace.yaml` · Src: [1]
- **[SUP-PUBLISHED-PACKAGE-OIDC-PROVENANCE] Published package carries OIDC provenance** — The publish workflow uses short-lived OIDC provenance to publish the package to the documented registry and uses no long-lived registry token secret.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/publish-schemas-package.yml`, `packages/schemas/package.json` · Src: [3], [4], project: docs/security.md
- **[SUP-STABLE-PUBLISH-RELEASE-BRANCH-RESTRICTION] Stable publishing is restricted to release branches** — Publishing runs only from the documented release branches when the published package changes, and a manual snapshot publish cannot release a stable version from an arbitrary ref.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/publish-schemas-package.yml` · Src: [2], [4], project: docs/security.md
- **[SUP-PUBLISHED-PACKAGE-CONTENT-ALLOWLIST] Published package contents are allowlisted** — The published tarball contains only the documented file allowlist and no generated type declaration with an explicit any type.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/package.json`, `packages/schemas/tsdown.config.ts`, `packages/schemas/LICENSE` · Src: [5], [1], project: AGENTS.md

## Sources

[1] pnpm workspaces — https://pnpm.io/workspaces (fetched 2026-11-04; pnpm 12.16.1)
[2] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions (fetched 2026-11-04)
[3] npm Docs: Generating provenance statements — https://docs.npmjs.com/generating-provenance-statements (fetched 2026-11-04)
[4] GitHub Docs: About security hardening with OpenID Connect — https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/about-security-hardening-with-openid-connect (fetched 2026-11-04)
[5] npm Docs: `package.json` `files` — https://docs.npmjs.com/cli/v11/configuring-npm/package-json#files (fetched 2026-11-04)
