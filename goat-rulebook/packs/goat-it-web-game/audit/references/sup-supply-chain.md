# SUP — Supply chain & dependencies

Third-party code that enters the repository, the CI install and the shipped Nitro server: how dependencies are classified, inventoried and kept current, how vulnerabilities are detected and governed, which pnpm install-time controls protect the install, how the Docker image carries provenance and an SBOM, how secrets are kept out of git history, how licenses of shipped packages are tracked, and how Renovate and OpenSSF Scorecard keep the supply chain observable. Nitro bundles or copies the runtime code into the server output, so the declared dependency classification can diverge from what ships; scope checks therefore compare tool coverage with what the build output ships.

The professional bar is a supply chain whose every shipped package is inventoried, audited, license-reviewed and installed under fail-closed controls, with leaks prevented at push time and posture measured externally.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Not in this category:** workflow hardening, action SHA pinning, `permissions`, rulesets, required status checks, digest promotion and deploy-time verification → CICD · image vulnerability scanning, `FROM` digest, `.dockerignore`, single Node/pnpm version source → PLAT · secrets in the client bundle or the production output, `SECURITY.md`, private vulnerability reporting, `security.txt` → SEC. **Diff triggers:** see the category index in `audit/index.md`.

## 1. Licenses

- **[SUP-CI-LICENCE-GATE-UNKNOWN-COPYLEFT] The licence gate fails on unknown or copyleft licences** — A CI step checks the shipped package licences against a licence allowlist and fails on an unknown or copyleft licence.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**`, `.github/actions/**` · Src: [1]
- **[SUP-PROJECT-LICENSE-CONSISTENT] Project license consistent** — The license declared in the package manifest matches the root license file.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `package.json`, `LICENSE` · Src: [1], [2]

## Sources

[1] pnpm licenses — https://pnpm.io/cli/licenses — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
[2] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (accessed 2026-10-31)
