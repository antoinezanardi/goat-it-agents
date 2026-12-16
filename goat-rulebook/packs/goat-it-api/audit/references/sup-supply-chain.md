# SUP — Supply chain & dependencies

Third-party code and automation that enter the Goat It API repository, its CI install, production image and published package: dependency inventory and freshness, vulnerability detection and response, install-time controls, lockfile and registry integrity, licences, automated update policy, published-package provenance, CI action pinning and sensitive-file hygiene. Every shipped runtime and published artifact is in scope, while the downstream clients keep their own supply chains.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** API keys, rate limiting, HTTP hardening → SEC · container image vulnerabilities, base-image digest, non-root user, ignore rules → PLAT · branch protection, release process, workflow permissions beyond action pinning → CICD · runtime timeouts, retries, cancellation → REL · alerting and log shipping → OPS

## Contents

- [1. Vulnerability management](#1-vulnerability-management)
- [2. Inventory and freshness](#2-inventory-and-freshness)
- [3. Licenses](#3-licenses)
- [4. Lockfile and registry integrity](#4-lockfile-and-registry-integrity)
- [5. Renovate and version tracking](#5-renovate-and-version-tracking)
- [6. Published package supply chain](#6-published-package-supply-chain)
- [7. Action pinning and CI inputs](#7-action-pinning-and-ci-inputs)
- [8. Sensitive files](#8-sensitive-files)
- [Sources](#sources)

## 1. Vulnerability management

- **[SUP-FULL-DEPENDENCY-AUDIT-HIGH-CLEAN] Full dependency audit is clean at high** — The full dependency audit, including development dependencies, exits 0 at the high severity threshold; every remaining advisory is governed by the recorded ignore policy (verified: pnpm 12.16.1).
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3], [25], project: docs/security.md
- **[SUP-SHIPPED-DEPENDENCY-AUDIT-HIGH-CLEAN] Shipped dependency audit is clean at high** — The production dependency audit at the high severity threshold reports no high or critical advisory outside the recorded ignore policy; ignored advisories are reported separately and each is governed by a recorded, owned, time-bounded exception (verified: pnpm 12.16.1).
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3], [25], project: docs/security.md
- **[SUP-PULL-REQUEST-DEPENDENCY-AUDIT] Dependency audit runs on every pull request** — Every pull request targeting the protected branches runs the dependency audit and fails on a high or critical advisory.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/build.yml`, `.github/actions/audit-dependencies/**` · Src: [3], [14], project: docs/security.md
- **[SUP-SCHEDULED-AUDIT-NEW-ADVISORY-DETECTION] Scheduled audit catches new advisories** — A scheduled workflow runs the full dependency audit at a weekly or shorter interval so advisories published against unchanged code are detected without a pull request.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/**` · Src: [3], [14], project: docs/security.md
- **[SUP-AUDIT-FLAG-SILENT-SUCCESS-PREVENTION] No audit flag silently succeeds** — Audit steps never mask registry errors, ignore unfixable advisories without a tracked dated exception or swallow a non-zero audit exit code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/**`, `.github/workflows/**`, `package.json` · Src: [3]
- **[SUP-AUDIT-IGNORE-OWNER-EXPIRY] Audit ignores carry owner and expiry** — Every ignored advisory is recorded by its advisory identifier with an owner and expiry date; no blanket identifier range or catch-all suppresses audit results.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `pnpm-workspace.yaml` · Src: [3]
- **[SUP-REPOSITORY-VULNERABILITY-ALERTS-ENABLED] Repository vulnerability alerts are enabled** — Repository vulnerability alerts are enabled, or a documented equivalent alert source covers both direct and transitive dependencies rather than only direct dependencies.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [11], [19], project: docs/security.md

## 2. Inventory and freshness

- **[SUP-OUTDATED-MAJOR-BUDGET] Outdated-major budget** — No direct dependency is more than one major version behind or unchanged for more than 12 months without a documented exception.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [5], project: docs/security.md
- **[SUP-RESOLVED-GRAPH-DUPLICATE-MAJOR-ABSENCE] Resolved graph has no unexplained duplicate majors** — The resolved dependency graph resolves each package to a single major version, unless a duplicate is recorded as an override with an exit condition.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1], [2]
- **[SUP-LOCKFILE-DEDUPLICATION-CHECK] Lockfile deduplication check passes** — The lockfile deduplication check exits 0, so no two lockfile entries resolve to versions that can be collapsed without a deliberate override (verified: pnpm 12.16.1).
  Evidence: `command` · Diff: ✗ · Severity: low · Src: [7]
- **[SUP-JUSTIFIED-TIME-BOUNDED-OVERRIDE] Overrides are justified and time-bounded** — Every workspace override links to an advisory or upstream issue and states its exit condition.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [2], [1]

## 3. Licenses

- **[SUP-COMPLETE-PRODUCTION-LICENCE-INVENTORY] Production licence inventory is complete** — The generated production-licence inventory is non-empty, lists every shipped package name and version, and is reviewed on dependency changes.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [4], [24]
- **[SUP-SHIPPED-UNAPPROVED-COPYLEFT-ABSENCE] No unapproved copyleft in the shipped set** — No GPL, AGPL or SSPL licence appears in production or transitive dependencies without a documented legal exception naming the package and obligation.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [4], [24], project: docs/security.md
- **[SUP-CI-LICENCE-ALLOWLIST-ENFORCEMENT] CI enforces the licence allowlist** — Continuous integration checks the production-licence inventory against the documented allowlist and fails on any unknown licence or any copyleft licence without a documented legal exception naming the package and obligation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**`, `.github/actions/**` · Src: [4], [14], project: docs/security.md

## 4. Lockfile and registry integrity

- **[SUP-COMMITTED-CURRENT-LOCKFILE] Lockfile is committed and current** — The dependency lockfile is tracked and a frozen install succeeds on a clean checkout, proving manifest and lockfile cannot drift.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [6], [8]
- **[SUP-FROZEN-PIPELINE-INSTALL] Every pipeline install is frozen** — Every continuous-integration install and container build performs a frozen install, and no pipeline step adds or upgrades a package.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/actions/install-project/**`, `.github/workflows/**`, `Dockerfile` · Src: [6], [14]
- **[SUP-HTTPS-REGISTRY-RESOLUTION] Registry resolution uses HTTPS only** — Every package resolves from the documented HTTPS registry or a declared HTTPS mirror; no lockfile entry uses plain HTTP, an unqualified alternate registry or a plain Git remote.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-lock.yaml`, `pnpm-workspace.yaml` · Src: [2], [8], project: docs/security.md
- **[SUP-LOCKFILE-EXOTIC-RESOLUTION-ABSENCE] Lockfile contains no exotic resolutions** — The lockfile contains no Git, direct tarball or local-file resolution, and no override introduces one.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `pnpm-lock.yaml`, `pnpm-workspace.yaml` · Src: [1], [2]
- **[SUP-WORKSPACE-MANIFEST-INSTALL-POLICY] Workspace manifest owns install policy** — Install-policy settings reside in the workspace manifest, and any registry configuration file contains only registry or authentication entries.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `pnpm-workspace.yaml` · Src: [2]

## 5. Renovate and version tracking

- **[SUP-UPDATE-AUTOMATION-HARDENED-PRESET-DIGEST-PIN] Update automation uses hardened presets and digest pins** — The dependency-update configuration extends a curated best-practice preset, keeps digest pinning enabled and schedules lockfile maintenance weekly.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json` · Src: [9], [10]
- **[SUP-UPDATE-AUTOMATION-VULNERABILITY-ALERTS] Update automation enables vulnerability alerts** — The dependency-update configuration enables vulnerability alerts for direct dependencies so advisories with a fix produce fix pull requests, while malicious-package detection blocks updates instead of proposing them.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/renovate.json` · Src: [10], [25]
- **[SUP-AUTOMERGE-RELEASE-AGE-CHECK-GATE] Automerge waits for release age and checks** — Automated updates merge only after the documented release age and after required checks or the merge queue pass; major-version updates are never automerged.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json` · Src: [9], [10], project: docs/security.md
- **[SUP-OFF-MANIFEST-VERSION-AUTOMATIC-TRACKING] Off-manifest versions are tracked automatically** — Every pinned runtime version outside the manifest and lockfile is covered by dependency-update automation through a built-in or custom manager.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json`, `Dockerfile`, `configs/node/.node-version`, `package.json` · Src: [10], [14]
## 6. Published package supply chain

- **[SUP-PUBLISHED-PACKAGE-WORKSPACE-LOCKFILE] Workspace lockfile covers the published package** — The published package has no independent lockfile and resolves through the root workspace lockfile, so one frozen install covers the application and the package.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `packages/schemas/package.json`, `pnpm-workspace.yaml` · Src: [8]
- **[SUP-PUBLISHED-PACKAGE-OIDC-PROVENANCE] Published package carries OIDC provenance** — The publish workflow uses short-lived OIDC provenance to publish the package to the documented registry and uses no long-lived registry token secret.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/publish-schemas-package.yml`, `packages/schemas/package.json` · Src: [15], [17], project: docs/security.md
- **[SUP-STABLE-PUBLISH-RELEASE-BRANCH-RESTRICTION] Stable publishing is restricted to release branches** — Publishing runs only from the documented release branches when the published package changes, and a manual snapshot publish cannot release a stable version from an arbitrary ref.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/publish-schemas-package.yml` · Src: [14], [17], project: docs/security.md
- **[SUP-PUBLISHED-PACKAGE-CONTENT-ALLOWLIST] Published package contents are allowlisted** — The published tarball contains only the documented file allowlist and no generated type declaration with an explicit any type.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/package.json`, `packages/schemas/tsdown.config.ts`, `packages/schemas/LICENSE` · Src: [20], [8], project: AGENTS.md

## 7. Action pinning and CI inputs

- **[SUP-REMOTE-ACTION-COMMIT-SHA-PIN] Remote actions are pinned to commit SHAs** — Every remote action or reusable workflow reference is pinned to a full commit SHA with its version documented in a comment; only local action paths are relative.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/**`, `.github/actions/**` · Src: [14], project: docs/security.md
- **[SUP-UNTRUSTED-PR-CODE-PRIVILEGE-ISOLATION] No untrusted pull-request code runs privileged** — No workflow checks out or executes pull-request head code under a privileged target trigger, and no fork-originated code receives a repository write token.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/**` · Src: [23], [14]
- **[SUP-WORKFLOW-LEAST-PRIVILEGE-PERMISSION] Workflow permissions are least-privilege** — Every workflow declares a read-only default permission set and grants individual jobs only the scopes they require; no workflow uses write-all or inherits default write permissions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**` · Src: [21], [14]
- **[SUP-CODE-SCANNING-PULL-REQUEST-MAIN] Code scanning covers pull requests and main** — Code scanning runs on every pull request targeting the protected branches and on pushes to the main branch, analyzing production source and uploading results with the documented security-events permission.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/build.yml`, `.github/workflows/release-creation.yml`, `.github/actions/code-ql/**` · Src: [22], [14], project: docs/security.md

## 8. Sensitive files

- **[SUP-ENVIRONMENT-FILE-GIT-IGNORE] Environment files are git-ignored** — Repository ignore rules cover every local and deployed environment file while only the documented template and test fixture remain tracked.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.gitignore`, `env/.env.example`, `env/.env.test` · Src: [12], [16], project: docs/security.md
- **[SUP-TRACKED-ENVIRONMENT-FILE-ABSENCE] No local or deployed environment file is tracked** — Only the documented template and test fixture are tracked; no local or deployed environment file is committed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `env/.env.example`, `env/.env.test` · Src: [12], [16], project: docs/security.md
- **[SUP-TRACKED-ENV-FILE-LIVE-CREDENTIAL-ABSENCE] Tracked environment files contain no live credentials** — Tracked environment template and test fixture contain only placeholders or test-only values, with no production or staging credential, secret, token, password or private key.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `env/.env.example`, `env/.env.test` · Src: [12], [16], project: AGENTS.md
- **[SUP-SECRET-SCANNING-PUSH-PROTECTION-ENABLED] Secret scanning and push protection are enabled** — Repository secret scanning with push protection reports enabled through the repository security settings.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [12], [13], [18]

## Sources

[1] pnpm: Mitigating supply chain attacks — https://pnpm.io/supply-chain-security (fetched 2026-11-04; pnpm 12.16.1)
[2] pnpm: Settings (`pnpm-workspace.yaml`) — https://pnpm.io/settings (fetched 2026-11-04; pnpm 12.16.1)
[3] pnpm audit — https://pnpm.io/cli/audit (fetched 2026-11-04; pnpm 12.16.1)
[4] pnpm licenses — https://pnpm.io/cli/licenses (fetched 2026-11-04; pnpm 12.16.1)
[5] pnpm outdated — https://pnpm.io/cli/outdated (fetched 2026-11-04; pnpm 12.16.1)
[6] pnpm install — https://pnpm.io/cli/install (fetched 2026-11-04; pnpm 12.16.1)
[7] pnpm dedupe — https://pnpm.io/cli/dedupe (fetched 2026-11-04; pnpm 12.16.1)
[8] pnpm workspaces — https://pnpm.io/workspaces (fetched 2026-11-04; pnpm 12.16.1)
[9] Renovate: Upgrade best practices — https://docs.renovatebot.com/upgrade-best-practices/ (fetched 2026-11-04)
[10] Renovate: Configuration options — https://docs.renovatebot.com/configuration-options/ (fetched 2026-11-04)
[11] GitHub Docs: About Dependabot alerts — https://docs.github.com/en/code-security/dependabot/dependabot-alerts/about-dependabot-alerts (fetched 2026-11-04)
[12] GitHub Docs: About secret scanning — https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning (fetched 2026-11-04)
[13] GitHub Docs: About push protection — https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection (fetched 2026-11-04)
[14] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions (fetched 2026-11-04)
[15] npm Docs: Generating provenance statements — https://docs.npmjs.com/generating-provenance-statements (fetched 2026-11-04)
[16] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[17] GitHub Docs: About security hardening with OpenID Connect — https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/about-security-hardening-with-openid-connect (fetched 2026-11-04)
[18] GitHub REST API: Get a repository (`security_and_analysis`) — https://docs.github.com/en/rest/repos/repos#get-a-repository (fetched 2026-11-04)
[19] GitHub REST API: Check if vulnerability alerts are enabled — https://docs.github.com/en/rest/repos/repos#check-if-vulnerability-alerts-are-enabled-for-a-repository (fetched 2026-11-04)
[20] npm Docs: `package.json` `files` — https://docs.npmjs.com/cli/v11/configuring-npm/package-json#files (fetched 2026-11-04)
[21] GitHub Docs: Workflow syntax — `permissions` — https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#permissions (fetched 2026-11-04)
[22] GitHub Docs: About code scanning with CodeQL — https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql (fetched 2026-11-04)
[23] GitHub Docs: Workflow syntax — `pull_request` and `pull_request_target` — https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#onpull_requestpull_request_targetbranchesbranches-ignore (fetched 2026-11-04)
[24] SPDX License List — https://spdx.org/licenses/ (fetched 2026-11-04)
[25] GitHub Advisory Database — https://github.com/advisories (fetched 2026-11-04)
