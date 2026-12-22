# SUP — node-pnpm module

## Vulnerability management

- **[SUP-FULL-DEPENDENCY-AUDIT-HIGH-CLEAN] Full dependency audit is clean at high** — A full dependency audit, including development dependencies and without the production-only mode, reports no advisory at high severity or above outside the documented ignore policy (verified: pnpm 12.16).
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[SUP-SHIPPED-DEPENDENCY-AUDIT-HIGH-CLEAN] Shipped dependency audit is clean at high** — The audit of the shipped dependency set reports no high or critical advisory outside the documented ignore policy, and ignored advisories are reported separately, each governed by an owned, time-bounded exception (verified: pnpm 12.16).
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[SUP-AUDIT-SCOPE-COVERS-SHIPPED-SET] Audit scope covers the shipped set** — Every package shipped by a production build is inside the scope of the CI vulnerability audit (a full dependency audit or an SBOM scan of the image).
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [1], [3]
- **[SUP-AUDIT-NOT-LIMITED-TO-PROD] Audit does not rely on the production-only mode** — While the manifest declares no runtime dependencies, no audit step relies only on the production-only audit mode, which audits only runtime and optional dependencies and therefore scans nothing (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1]
- **[SUP-PULL-REQUEST-DEPENDENCY-AUDIT] Dependency audit runs on every pull request** — Every pull request targeting a protected branch runs the dependency audit and fails on a high or critical advisory.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [4], [18], project: @decision
- **[SUP-SCHEDULED-AUDIT-NEW-ADVISORY-DETECTION] Scheduled audit catches new advisories** — A scheduled workflow runs the full dependency audit at a weekly or shorter interval, so advisories published against unchanged code are detected without a pull request.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [3], [4], project: @decision
- **[SUP-AUDIT-FLAG-SILENT-SUCCESS-PREVENTION] No audit flag silently succeeds** — No audit invocation ignores registry errors or swallows a non-zero exit code, and ignoring unfixable advisories is absent or paired with a tracked, dated exception (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1]
- **[SUP-AUDIT-IGNORE-OWNER-EXPIRY] Audit ignores carry owner and expiry** — Every ignored advisory is recorded by its GitHub advisory identifier with an owner and an expiry date, no range or catch-all suppresses results, and stale ignores are pruned (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[SUP-REGISTRY-SIGNATURES-VERIFIED] Registry signatures verified** — A CI step verifies registry signatures and fails on an invalid signature or on an unsigned package from a registry that publishes signing keys (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[SUP-PATCH-SLA-OBSERVED] Patch SLA observed** — No medium-or-higher advisory against the shipped package set stays open longer than the documented patch window.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [5], project: @decision

## Inventory and freshness

- **[SUP-RUNTIME-DEV-CLASSIFICATION-EXPLICIT] Runtime and dev classification explicit** — The manifest declares the packages that ship in the production build as runtime dependencies, or the repository documents that audit, license and SBOM scope is derived from the build output instead of the production-only flag.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [3], project: @decision
- **[SUP-SHIPPED-RUNTIME-SET-INVENTORIED] Shipped runtime set inventoried** — After a production build, the shipped packages are enumerated (name and version list or image SBOM) into a non-empty inventory; a zero-package result from a production-only tool run is a failure.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [1], [6], [3]
- **[SUP-NO-PHANTOM-DEPENDENCIES] No phantom dependencies** — Every bare-specifier import in production code resolves to a package declared in the manifest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7]
- **[SUP-NO-UNUSED-DEPENDENCIES] No unused dependencies** — A dependency checker reports zero unused and zero undeclared packages, or each remaining entry is justified (framework module, CLI-only tool, peer requirement).
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [7]
- **[SUP-OUTDATED-MAJOR-BUDGET] Outdated-major budget** — No direct dependency is further behind than the documented major-version budget, which never exceeds one major version, or unchanged for longer than the documented maintenance window, which never exceeds 12 months, without a documented exception.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [8], [12], project: @decision
- **[SUP-RESOLVED-GRAPH-DUPLICATE-MAJOR-ABSENCE] Resolved graph has no unexplained duplicate majors** — The resolved dependency graph resolves each package to a single major version, unless a duplicate is recorded as an override with an exit condition.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [9], [7]
- **[SUP-LOCKFILE-DEDUPLICATION-CHECK] Lockfile deduplication check passes** — The lockfile deduplication check exits 0, so no two lockfile entries resolve to versions that can be collapsed without a deliberate override (verified: pnpm 12.16.1).
  Evidence: `command` · Diff: ✗ · Severity: low · Src: [10]
- **[SUP-NO-DEPRECATED-PACKAGES] No deprecated packages** — Installing dependencies emits no deprecation warning, and every muted deprecation names an owner and a removal issue (verified: pnpm 12.16).
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [11]
- **[SUP-PRERELEASE-HYGIENE] Prerelease hygiene** — The lockfile resolves no prerelease version unless the package is explicitly justified in the pull request or decision doc.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12]
- **[SUP-JUSTIFIED-TIME-BOUNDED-OVERRIDE] Overrides are justified and time-bounded** — Every dependency override, removal and peer-version allowance links to an advisory or upstream issue and states its exit condition (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [9], [11]

## Licenses

- **[SUP-COMPLETE-PRODUCTION-LICENCE-INVENTORY] Shipped licence inventory is complete** — A licence inventory of the shipped set is non-empty, lists every shipped package name and version, and is reviewed on dependency changes; a production-only listing is not used while the manifest declares no runtime dependencies.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [6], [13], [3]
- **[SUP-SHIPPED-UNAPPROVED-COPYLEFT-ABSENCE] No unapproved copyleft in the shipped set** — No GPL, AGPL or SSPL licence appears in the shipped set, transitive packages included, without a documented legal exception naming the package and obligation.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [6], [13], project: @decision
- **[SUP-CI-LICENCE-ALLOWLIST-ENFORCEMENT] CI enforces the licence allowlist** — Continuous integration checks the shipped package licences against the documented allowlist and fails on an unknown licence or a copyleft licence without a documented legal exception.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [4], project: @decision

## Lockfile and registry integrity

- **[SUP-COMMITTED-CURRENT-LOCKFILE] Lockfile is committed and current** — The dependency lockfile is tracked and a frozen install succeeds on a clean checkout, proving manifest and lockfile cannot drift.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [14], [15]
- **[SUP-FROZEN-PIPELINE-INSTALL] Every pipeline install is frozen** — Every continuous-integration install and image build installs exactly from the lockfile, and no pipeline step adds or changes a dependency.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [14], [4], [18], project: @decision
- **[SUP-HTTPS-REGISTRY-RESOLUTION] Packages resolve from declared HTTPS registries** — Every package resolves from the documented HTTPS registry or a declared HTTPS mirror, and any additional registry is declared so lockfile keys are registry-qualified; no lockfile entry uses plain HTTP, an unqualified alternate registry or a plain Git remote (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [15], [9], [11], project: @decision
- **[SUP-LOCKFILE-EXOTIC-RESOLUTION-ABSENCE] Lockfile contains no exotic resolutions** — The lockfile contains no Git, direct tarball or local-file resolution, and no override introduces one.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9], [7], [11]
- **[SUP-WORKSPACE-MANIFEST-INSTALL-POLICY] Workspace manifest owns install policy** — Install-policy settings live in the workspace settings file, and any registry configuration file holds only registry and authentication entries.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [7]

## Install-time controls

- **[SUP-BUILD-APPROVALS-PINNED-PER-VERSION] Build approvals pinned per version** — Every approval of a dependency build script names an exact package version (or a git commit for git dependencies); a bare package name approves every future version's install scripts (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [16]
- **[SUP-NO-BLANKET-BUILD-APPROVAL] No blanket build approval** — No blanket approval of dependency build scripts exists, and disabling scripts is not used to bypass the build-approval review (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [16]
- **[SUP-STRICT-DEP-BUILDS-KEPT] Strict dependency builds kept** — An unreviewed dependency install script fails the install instead of only warning, because strict dependency builds are not disabled (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [16]
- **[SUP-RELEASE-AGE-FLOOR] Release-age floor** — The minimum age of a new package version before it can be installed is at least the documented floor, or a lower value is backed by a recorded risk acceptance.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [11], [12], project: @decision
- **[SUP-RELEASE-AGE-EXCLUSION-HYGIENE] Release-age exclusion hygiene** — Release-age exclusions name exact package versions; a bare name or scope pattern exempts every version and carries a written justification, exclusions added by automatic fixes are reviewed, and stale exclusions are pruned automatically (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], [1]
- **[SUP-STRICT-RELEASE-AGE-ENFORCEMENT] Strict release-age enforcement** — Release-age enforcement is strict, so resolution fails instead of falling back to a too-young version (strict by default only when a minimum release age is configured explicitly) (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11]
- **[SUP-MISSING-PUBLISH-TIME-FAILS-CLOSED] Missing publish time fails closed** — Resolution fails closed when registry metadata omits a package's publish time, because the default silently skips the age and trust checks (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11]
- **[SUP-TRUST-POLICY-ENABLED] Install trust downgrades are rejected** — The install trust policy rejects a package whose trust evidence is weaker than that of earlier versions, every trust exclusion is an exact package version with a justification, and the policy is re-applied to every lockfile entry on install (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9], [11]
- **[SUP-EXOTIC-SUBDEPENDENCIES-BLOCKED] Exotic subdependencies blocked** — The block on subdependencies resolved from git or tarball sources is not disabled (verified: pnpm 12.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [11]

## Update automation

- **[SUP-UPDATE-AUTOMATION-HARDENED-PRESET-DIGEST-PIN] Update automation uses hardened presets and digest pins** — The dependency-update configuration extends a curated best-practice preset that pins digests (action pins included, kept current) and development dependencies, delays every upgrade until the documented release age, enables abandonment and release-age security checks and schedules lockfile maintenance weekly.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], [17]
- **[SUP-UPDATE-AUTOMATION-VULNERABILITY-ALERTS] Update automation enables vulnerability alerts** — The dependency-update configuration enables vulnerability alerts, so advisories with a fix produce fix pull requests.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [17], [12]
- **[SUP-OSV-VULNERABILITY-ALERTS] OSV alerts and malicious-package blocking** — The dependency-update configuration enables OSV vulnerability alerts, and malicious-package detection blocks an update instead of proposing it.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [12], [17], [2]
- **[SUP-AUTOMERGE-RELEASE-AGE-CHECK-GATE] Automerge waits for release age and checks** — Automated updates merge only after the documented release age and after required checks or the merge queue pass, and major-version updates are never automerged.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], [17], project: @decision
- **[SUP-OFF-MANIFEST-VERSION-AUTOMATIC-TRACKING] Off-manifest versions are tracked automatically** — Every version pinned outside the manifest and lockfile (for example the runtime version file or a package-manager install in an image build) is covered by a built-in or custom update-automation manager.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [17], [4]

## Sources

[1] pnpm audit — https://pnpm.io/cli/audit (fetched 2026-11-04; pnpm 12.16.1)
[2] GitHub Advisory Database — https://github.com/advisories (fetched 2026-11-04)
[3] Docker Docs: SBOM attestations — https://docs.docker.com/build/metadata/attestations/sbom/ — fetched 2026-10-31 (accessed 2026-10-31)
[4] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions (fetched 2026-11-04)
[5] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (accessed 2026-10-31)
[6] pnpm licenses — https://pnpm.io/cli/licenses — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[7] pnpm: Settings (pnpm-workspace.yaml) — https://pnpm.io/settings — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[8] pnpm outdated — https://pnpm.io/cli/outdated (fetched 2026-11-04; pnpm 12.16.1)
[9] pnpm: Mitigating supply chain attacks — https://pnpm.io/supply-chain-security (fetched 2026-11-04; pnpm 12.16.1)
[10] pnpm dedupe — https://pnpm.io/cli/dedupe (fetched 2026-11-04; pnpm 12.16.1)
[11] pnpm: Dependency Resolution Settings — https://pnpm.io/settings/dependency-resolution — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[12] Renovate: Upgrade best practices — https://docs.renovatebot.com/upgrade-best-practices/ — fetched 2026-10-31 (docs for Renovate 44.198)
[13] SPDX License List — https://spdx.org/licenses/ (fetched 2026-11-04)
[14] pnpm install — https://pnpm.io/cli/install (fetched 2026-11-04; pnpm 12.16.1)
[15] pnpm workspaces — https://pnpm.io/workspaces (fetched 2026-11-04; pnpm 12.16.1)
[16] pnpm: Build Settings — https://pnpm.io/settings/build — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[17] Renovate: Configuration options — https://docs.renovatebot.com/configuration-options/ (fetched 2026-11-04)
[18] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-10-31 (main branch)
