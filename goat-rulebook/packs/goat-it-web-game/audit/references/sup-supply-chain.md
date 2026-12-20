# SUP — Supply chain & dependencies

Third-party code that enters the repository, the CI install and the shipped Nitro server: how dependencies are classified, inventoried and kept current, how vulnerabilities are detected and governed, which pnpm install-time controls protect the install, how the Docker image carries provenance and an SBOM, how secrets are kept out of git history, how licenses of shipped packages are tracked, and how Renovate and OpenSSF Scorecard keep the supply chain observable. Nitro bundles or copies the runtime code into the server output, so the declared dependency classification can diverge from what ships; scope checks therefore compare tool coverage with what the build output ships.

The professional bar is a supply chain whose every shipped package is inventoried, audited, license-reviewed and installed under fail-closed controls, with leaks prevented at push time and posture measured externally. The platinum aims at the end of the category raise the bar beyond conformance: a recorded high OpenSSF Scorecard result and the OpenSSF Best Practices passing badge.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Not in this category:** workflow hardening, action SHA pinning, `permissions`, rulesets, required status checks, digest promotion and deploy-time verification → CICD · image vulnerability scanning, `FROM` digest, `.dockerignore`, single Node/pnpm version source → PLAT · secrets in the client bundle or the production output, `SECURITY.md`, private vulnerability reporting, `security.txt` → SEC. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Inventory & hygiene](#1-inventory--hygiene)
- [2. Vulnerability management](#2-vulnerability-management)
- [3. pnpm install-time controls](#3-pnpm-install-time-controls)
- [4. Provenance, SBOM & attestations](#4-provenance-sbom--attestations)
- [5. Secret-leak prevention](#5-secret-leak-prevention)
- [6. Licenses](#6-licenses)
- [7. Renovate, bots & Scorecard](#7-renovate-bots--scorecard)
- [8. Platinum aims](#8-platinum-aims)
- [Sources](#sources)

## 1. Inventory & hygiene

- **[SUP-RUNTIME-DEV-CLASSIFICATION-EXPLICIT] Runtime and dev classification explicit** — The manifest declares the packages that ship in the server output as runtime dependencies, or the repository documents that every package is a development dependency and that audit, license and SBOM scope is derived from the build output instead of the production-only flag.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json` · Src: [5], [9], project: docs/security.md
- **[SUP-SHIPPED-RUNTIME-SET-INVENTORIED] Shipped runtime set inventoried** — After a production build, the packages in the server output are enumerated (name@version list or image SBOM) into a non-empty inventory; a zero-package result from a production-only tool run is treated as a failure, not as a clean result.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [5], [6], [9]
- **[SUP-NO-PHANTOM-DEPENDENCIES] No phantom dependencies** — Every bare-specifier import in application, server, shared and module code resolves to a package declared in the manifest; code never relies on a transitive package that the package manager's isolated install layout happens to expose.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `app/**`, `server/**`, `shared/**`, `modules/**` · Src: [2]
- **[SUP-NO-UNUSED-DEPENDENCIES] No unused dependencies** — A dependency checker reports zero unused and zero undeclared packages, or each remaining entry is justified (Nuxt module, CLI-only tool, peer requirement).
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [2]
- **[SUP-OUTDATED-MAJOR-BUDGET] Outdated-major budget** — The outdated-dependency report shows no direct dependency further behind than the documented major-version budget and no package untouched for longer than the documented maintenance window without a documented exception.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [7], project: docs/security.md
- **[SUP-NO-DEPRECATED-PACKAGES] No deprecated packages** — Installing dependencies emits no deprecation warning, and every muted deprecation names an owner and a removal issue (verified: pnpm 12.16).
  Evidence: `command` · Diff: ✗ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [3]
- **[SUP-PRERELEASE-HYGIENE] Prerelease hygiene** — The lockfile resolves no prerelease version unless the package is explicitly justified in the pull request or decision doc.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-lock.yaml` · Src: [7]
- **[SUP-OVERRIDES-JUSTIFIED] Overrides justified** — Every dependency override (including removals) and every peer-dependency version allowance links to an advisory or upstream issue and states its exit condition (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [1], [3]

## 2. Vulnerability management

- **[SUP-AUDIT-NOT-LIMITED-TO-PROD] Audit does not rely on the production-only mode** — While the manifest declares no runtime dependencies, no audit step relies only on the production-only audit mode, which audits only runtime and optional dependencies and therefore scans nothing (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/actions/audit-dependencies/**`, `package.json` · Src: [5]
- **[SUP-AUDIT-SCOPE-COVERS-SHIPPED-SET] Audit scope covers the shipped set** — Every package present in the server output after a production build is inside the scope of the CI vulnerability audit (a full dependency audit or an SBOM scan of the image).
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [5], [9]
- **[SUP-FULL-AUDIT-CLEAN-AT-HIGH] Full audit reports no high advisory** — A full dependency audit, without the production-only mode, reports no advisory at high severity or above, or every remaining advisory is ignored under the ignore-list governance rule.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [5]
- **[SUP-AUDIT-ON-EVERY-PULL-REQUEST] Audit on every pull request** — The dependency audit job runs on every pull request targeting a protected branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/build.yml`, `.github/actions/audit-dependencies/**` · Src: [5], [13]
- **[SUP-SCHEDULED-AUDIT] Scheduled audit** — A scheduled workflow runs the dependency audit (full scope or image SBOM) so new advisories against unchanged code are detected without a pull request.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/**` · Src: [5], [9]
- **[SUP-NO-SILENT-AUDIT-ESCAPES] No silent audit escapes** — No audit invocation ignores registry errors (which would exit successfully on a registry failure), and ignoring unfixable advisories is absent or paired with a tracked, dated exception (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/actions/**`, `.github/workflows/**`, `package.json` · Src: [5]
- **[SUP-IGNORE-LIST-GOVERNANCE] Ignore-list governance** — Ignored advisories are recorded as GitHub advisory IDs only (CVE IDs are not recognized), each with an owner and an expiry comment, and stale ignores are pruned automatically (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [5]
- **[SUP-REGISTRY-SIGNATURES-VERIFIED] Registry signatures verified** — A CI step verifies registry signatures and fails on an invalid signature or on an unsigned package from a registry that publishes signing keys (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/**`, `.github/workflows/**` · Src: [5]
- **[SUP-DEPENDENCY-REVIEW-ON-PULL-REQUESTS] Dependency review on pull requests** — A dependency-review check runs on every pull request, fails it when the pull request introduces an advisory at or above the documented severity threshold and reports what it found.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**` · Src: [14], project: docs/security.md
- **[SUP-DEPENDABOT-ALERTS-ENABLED] Dependabot alerts enabled** — GitHub Dependabot alerts are enabled for the repository, so the update bot's vulnerability pull requests have an advisory signal.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [7], [8]
- **[SUP-PATCH-SLA-OBSERVED] Patch SLA observed** — No medium-or-higher advisory against the shipped package set stays open longer than the documented patch window.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [12], project: docs/security.md

## 3. pnpm install-time controls

- **[SUP-SETTINGS-LOCATION] Install settings location** — Package-manager install settings live in the workspace settings file; a registry configuration file, when present, holds only registry and authentication entries, never install-policy settings.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `pnpm-workspace.yaml` · Src: [2]
- **[SUP-BUILD-APPROVALS-PINNED-PER-VERSION] Build approvals pinned per version** — Every approval of a dependency build script names an exact package version (or a git commit for git dependencies); a bare package name approves every future version's install scripts (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [4]
- **[SUP-NO-BLANKET-BUILD-APPROVAL] No blanket build approval** — No blanket approval of dependency build scripts exists, and disabling scripts is not used to bypass the build-approval review (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `pnpm-workspace.yaml` · Src: [4]
- **[SUP-STRICT-DEP-BUILDS-KEPT] Strict dependency builds kept** — An unreviewed dependency install script fails the install instead of only warning, because strict dependency builds are not disabled (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [4]
- **[SUP-RELEASE-AGE-FLOOR] Release-age floor** — The minimum age of a new package version before it can be installed is at least the documented floor, or a lower value is backed by a recorded risk acceptance.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [1], [3], [7], project: docs/security.md
- **[SUP-RELEASE-AGE-EXCLUSION-HYGIENE] Release-age exclusion hygiene** — Release-age exclusions name exact package versions; a bare name or scope pattern exempts every version and carries a written justification, exclusions added by automatic fixes are reviewed, and stale exclusions are pruned automatically (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [3], [5]
- **[SUP-STRICT-RELEASE-AGE-ENFORCEMENT] Strict release-age enforcement** — Release-age enforcement is strict, so resolution fails instead of falling back to a too-young version (strict by default only when a minimum release age is configured explicitly) (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [3]
- **[SUP-MISSING-PUBLISH-TIME-FAILS-CLOSED] Missing publish time fails closed** — Resolution fails closed when registry metadata omits a package's publish time, because the default silently skips the age and trust checks (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [3]
- **[SUP-TRUST-POLICY-ENABLED] Install trust downgrades are rejected** — The install trust policy rejects a package whose trust evidence is weaker than that of earlier versions, every trust exclusion is an exact package version with a justification, and the policy is re-applied to every lockfile entry on install (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `pnpm-workspace.yaml` · Src: [1], [3]
- **[SUP-EXOTIC-SUBDEPENDENCIES-BLOCKED] Exotic subdependencies blocked** — Only direct dependencies may come from git or tarball URLs; subdependencies from such sources are blocked, and the block is not disabled (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml` · Src: [1], [3]
- **[SUP-NO-EXOTIC-LOCKFILE-RESOLUTIONS] No exotic resolutions in the lockfile** — The lockfile contains no transitive `git+` or direct tarball URL resolution.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `pnpm-lock.yaml` · Src: [1], [3]
- **[SUP-REGISTRY-PINNED] Registry pinned** — Packages resolve only from the HTTPS public npm registry (or a declared mirror); any additional registry is declared so that lockfile keys are registry-qualified and substitution is detectable (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `pnpm-workspace.yaml`, `pnpm-lock.yaml` · Src: [1], [3]
- **[SUP-FROZEN-INSTALLS-EVERYWHERE] Frozen installs everywhere** — Every CI install and the container image build install exactly from the lockfile; no workflow or image build step adds or changes dependencies.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/actions/install-project/**`, `.github/workflows/**`, `Dockerfile` · Src: [13]

## 4. Provenance, SBOM & attestations

- **[SUP-BUILD-PROVENANCE-ATTESTATION] Build provenance attestation** — The image publishing job attests the pushed image digest and publishes the attestation to the registry.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/docker-build-and-push.yml`, `.github/actions/docker-build/**` · Src: [10]
- **[SUP-PROVENANCE-VERIFIABLE] Provenance verifiable** — When the image is attested, its provenance attestation verifies successfully for the latest published production and staging images.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [10]
- **[SUP-SBOM-ATTESTATION-ATTACHED] SBOM attestation attached** — The image build attaches an SPDX SBOM attestation to the pushed digest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/docker-build-and-push.yml`, `.github/actions/docker-build/**` · Src: [9]
- **[SUP-BUILD-STAGE-SBOM-COVERAGE] Build-stage SBOM coverage** — When an SBOM attestation is generated, builder-stage dependencies are scanned, not only the final runtime stage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile` · Src: [9]
- **[SUP-SBOM-PUBLISHED-AND-NON-EMPTY] SBOM published and non-empty** — The SBOM of the latest published image is retrievable from the registry attestation or a release asset and lists the Node packages shipped in the server output.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [9], [13]

## 5. Secret-leak prevention

- **[SUP-SECRET-SCANNING-ENABLED] Secret scanning enabled** — Repository secret scanning is enabled.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [11]
- **[SUP-PUSH-PROTECTION-ENABLED] Push protection enabled** — Repository-level push protection is enabled (it is off by default).
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [11]
- **[SUP-CUSTOM-PUSH-PROTECTION-PATTERNS] Custom push-protection patterns** — Push protection (built-in plus custom patterns) covers every credential type the project uses: registry access tokens, GitHub tokens, SSH private keys and CI scanner tokens.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11]
- **[SUP-PUSH-PROTECTION-BYPASSES-REVIEWED] Push-protection bypasses reviewed** — No push-protection bypass stays unreviewed within the documented lookback window; every bypass is resolved and its reason recorded.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [11], project: docs/security.md
- **[SUP-FULL-HISTORY-SECRET-SCAN] Full-history secret scan** — A secret scan of the whole git history (including deleted env files and keys) reports no live secret.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [12]
- **[SUP-LEAKED-SECRETS-ROTATED] Leaked secrets rotated** — Every secret ever found in history has been rotated at its provider, not only deleted from the tree.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [12]
- **[SUP-ENV-FILES-IGNORED] Env files ignored** — The gitignore rules ignore env files and re-include only the committed templates and test fixtures.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.gitignore` · Src: [12]
- **[SUP-NO-OTHER-ENV-FILE-TRACKED] No other env file tracked** — The tracked file list contains no env file other than the committed templates and test fixtures, in particular no force-added local, staging or production env file.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `envs/.env*` · Src: [12]
- **[SUP-TRACKED-ENV-NO-LIVE-CREDENTIALS] Tracked env files hold no live credentials** — Committed env templates and test fixtures contain only placeholders or sandbox values; no production or staging key, DSN token or password appears in them.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `envs/.env*` · Src: [12]

## 6. Licenses

- **[SUP-SHIPPED-LICENSE-INVENTORY] Shipped-license inventory** — A license listing of the shipped set (the server output packages or the image SBOM licenses) is non-empty and reviewed; a production-only listing is not used while the manifest declares no runtime dependencies.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [6], [9]
- **[SUP-NO-UNAPPROVED-COPYLEFT] No unapproved copyleft** — No GPL, AGPL or SSPL license appears in the shipped set, transitive packages included, without a documented legal exception.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [6]
- **[SUP-CI-LICENSE-GATE] CI license gate** — A CI step checks the shipped package licenses against a license allowlist and fails on an unknown or copyleft license.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**`, `.github/actions/**` · Src: [6]
- **[SUP-PROJECT-LICENSE-CONSISTENT] Project license consistent** — The license declared in the package manifest matches the root license file.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `package.json`, `LICENSE` · Src: [6], [12]

## 7. Renovate, bots & Scorecard

- **[SUP-RENOVATE-BEST-PRACTICES-PRESET] Update bot uses a best-practices preset** — The update bot extends a curated preset set that pins digests and development dependencies, enables abandonment and release-age security checks, and schedules weekly lockfile maintenance.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json` · Src: [7]
- **[SUP-VULNERABILITY-ALERTS-NOT-DISABLED] Vulnerability alerts not disabled** — The update bot configuration does not disable vulnerability alerts, so it opens security pull requests from GitHub advisory alerts.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/renovate.json` · Src: [7], [8]
- **[SUP-OSV-VULNERABILITY-ALERTS] OSV vulnerability alerts** — The update bot configuration enables OSV vulnerability alerts, adding OSV advisories and malicious-package detection.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json` · Src: [7], [8]
- **[SUP-AUTOMERGE-GUARDRAILS] Automerge guardrails** — When automerge is enabled for third-party packages, those rules wait at least the documented release age and merge through required checks or a merge queue.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json` · Src: [7], project: docs/security.md
- **[SUP-OFF-MANIFEST-VERSIONS-TRACKED] Off-manifest versions tracked** — Every version pinned outside the manifest and the lockfile (for example a package manager install in the image build, the declared package manager version or the Node version file) is updated by a built-in update-bot manager or a custom manager entry.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/renovate.json`, `Dockerfile` · Src: [8]
- **[SUP-SCORECARD-WIRED] OpenSSF Scorecard wired** — A Scorecard workflow runs on a schedule and publishes its results, and a target score is recorded and tracked.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**` · Src: [13]

## 8. Platinum aims

- **[SUP-SCORECARD-SCORE-AT-TARGET] Scorecard score meets the documented target** — The latest published OpenSSF Scorecard aggregate score meets the documented target score, and every check scoring below the maximum has a recorded reason.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Src: [13], project: docs/security.md
- **[SUP-BEST-PRACTICES-BADGE-PASSING] OpenSSF Best Practices badge passing** — The repository holds the OpenSSF Best Practices badge at the passing level, with the criteria answers kept current.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: info · Src: [12]

## Sources

[1] pnpm: Mitigating supply chain attacks — https://pnpm.io/supply-chain-security — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[2] pnpm: Settings (pnpm-workspace.yaml) — https://pnpm.io/settings — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[3] pnpm: Dependency Resolution Settings — https://pnpm.io/settings/dependency-resolution — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[4] pnpm: Build Settings — https://pnpm.io/settings/build — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[5] pnpm audit — https://pnpm.io/cli/audit — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[6] pnpm licenses — https://pnpm.io/cli/licenses — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[7] Renovate: Upgrade best practices — https://docs.renovatebot.com/upgrade-best-practices/ — fetched 2026-10-31 (docs for Renovate 44.198)
[8] Renovate: Configuration options — https://docs.renovatebot.com/configuration-options/ — fetched 2026-10-31 (docs for Renovate 44.198)
[9] Docker Docs: SBOM attestations — https://docs.docker.com/build/metadata/attestations/sbom/ — fetched 2026-10-31 (accessed 2026-10-31)
[10] GitHub Docs: Using artifact attestations to establish provenance for builds — https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds — fetched 2026-10-31 (accessed 2026-10-31)
[11] GitHub Docs: About push protection — https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection — fetched 2026-10-31 (accessed 2026-10-31)
[12] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (accessed 2026-10-31)
[13] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-10-31 (main branch)
[14] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-10-31 (accessed 2026-10-31)
