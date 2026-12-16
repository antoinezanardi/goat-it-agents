# DOCS — Documentation & developer experience

Scope: human-facing documentation and contributor experience — the maintained documentation set and its registration, onboarding path and command truth, contribution workflow and community health files, environment example, API and request documentation, decision records, changelog quality and script discoverability.

The professional bar: documentation matches the repository as it exists today, every documented command and procedure works from a fresh clone, machine-readable sources are cited rather than copied, and behavior changes update their documents in the same change.

**Decision doc:** `.github/CONTRIBUTING.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** `.opencode/**`, `AGENTS.md` and Copilot instruction accuracy → AGENT · security policy and vulnerability disclosure content → SEC · CI workflows, required checks and release automation → CICD · test-guide drift against test configuration and spec layout → TEST · environment-variable runtime behaviour and Node/pnpm parity across configs → PLAT · dependency licence inventory → SUP · code comments and docstrings → CODE

## Contents

- [1. Documentation set and registration](#1-documentation-set-and-registration)
- [2. README and onboarding](#2-readme-and-onboarding)
- [3. CONTRIBUTING and workflow](#3-contributing-and-workflow)
- [4. Environment example](#4-environment-example)
- [5. API documentation](#5-api-documentation)
- [6. Developer experience](#6-developer-experience)
- [Sources](#sources)

## 1. Documentation set and registration

- **[DOCS-MAINTAINED-DOCUMENTS-REGISTERED] Every maintained document is registered** — Every maintained guide under the documentation tree is registered in the repository documentation index with a one-line purpose, no listed entry is missing from disk, and git-ignored workflow artifacts stay unregistered.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `AGENTS.md`, `docs/*.md` · Src: [1], [8], project: AGENTS.md
- **[DOCS-ARCHITECTURE-PLACEMENT-AUTHORITY] Architecture guide is the sole placement authority** — The architecture guide is the single source of truth for placement, naming, dependency direction and companion conventions; other documents link to it instead of restating different rules, and it links back to guides that own their procedures.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md`, `AGENTS.md`, `README.md`, `.github/CONTRIBUTING.md` · Src: [8], project: docs/architecture.md
- **[DOCS-NAMES-HEADING-STRUCTURE-CONSISTENT] Document names and heading structure are consistent** — Maintained documents use lowercase kebab-case markdown names, start with a single H1 title and use heading levels without gaps; a renamed document keeps one canonical path with no duplicate stub.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `README.md`, `.github/CONTRIBUTING.md` · Src: [8]
- **[DOCS-GUIDE-STANDARD-STRUCTURE] Guides follow the documented standard structure** — Every maintained guide follows the documented standard structure: one H1 title, a scope paragraph, a mandatory table of contents, an audience section naming its readers and a neighboring-guide block linking each related guide with a one-line purpose or an explicit none marker; a guide describes the repository as it is today and cites no closed issue or merged pull request.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md` · Src: [8], project: docs/architecture.md
- **[DOCS-DECISION-RECORD-PROTOCOL] Decision records follow the documented protocol** — Every audit decision section is the last H2 of its document, opens with the documented protocol intro line, and each entry follows the documented dated entry format and required fields.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md`, `.github/CONTRIBUTING.md` · Src: [7], project: AGENTS.md
- **[DOCS-WORKFLOW-ARTIFACTS-UNTRACKED-EXCLUDED] Workflow artifacts stay untracked and out of maintained docs** — Git-ignored workflow artifact directories remain untracked and outside the maintained documentation set, and no maintained guide depends on a file absent from a fresh clone.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/architecture.md`, `.gitignore`, `AGENTS.md` · Src: [1], project: AGENTS.md

## 2. README and onboarding

- **[DOCS-ONBOARDING-PURPOSE-SETUP-ENTRYPOINTS] Onboarding states purpose, setup and entry points** — The onboarding document opens with the product name and a one-sentence jargon-free purpose, and provides or links explicit sections for installation, run, build, tests, code analysis, releases, documentation and licence.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md` · Src: [2], [3]
- **[DOCS-ONBOARDING-COMMANDS-RESOLVE] Onboarding commands exist and resolve** — Every package-manager command quoted in the onboarding document is valid for the documented package manager: script invocations resolve to a declared project script, built-in commands are accepted as built-ins, the documented package manager and named flags are used, and no dead, renamed or alternative-manager command is advertised.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `README.md`, `package.json` · Src: [2], [3], [14], [15], [16], [17], project: .github/CONTRIBUTING.md
- **[DOCS-ONBOARDING-PREREQUISITES-TOOLCHAIN] Onboarding prerequisites match the enforced toolchain** — The onboarding document's installation section names the runtime version source, the package manager from the manifest and the container runtime for the acceptance database; it does not present an alternative package manager as the primary path.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `package.json`, `configs/node/.node-version` · Src: [2], [3]
- **[DOCS-ONBOARDING-LINKS-INDEX-RESOLVE] Onboarding links and documentation index resolve** — Every badge and relative link in the onboarding document resolves, the documentation section lists exactly the maintained guides with current paths, and release, issue and contribution links target the live repository rather than a placeholder.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `docs/*.md`, `CHANGELOG.md` · Src: [2], [3]
- **[DOCS-FRESH-CLONE-SERVER-STEPS] Fresh clone runs the server using documented steps** — Following only the onboarding document (install, environment file, database, development command) in an isolated fresh clone yields a running development server on the documented host and port; every prerequisite and manual step is written down, including the container start command for the acceptance database. Manual verification: the maintainer performs this fresh-clone onboarding check in an isolated environment and records the confirmation.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [2], [3], project: README.md

## 3. CONTRIBUTING and workflow

- **[DOCS-CONTRIBUTION-INTEGRATION-BRANCH] Contribution workflow targets the integration branch** — The contribution guide, onboarding document, pull-request template and pull-request helper script agree that contributions branch from the integration branch and open pull requests against it, while the release branch receives only release pull requests; no document instructs a pull request to the release branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `README.md`, `scripts/**` · Src: [3], [9], project: docs/ci-cd.md
- **[DOCS-DOCUMENTED-GATES-ENFORCED-MATCH] Documented quality gates match the enforced gates** — The contribution guide and onboarding document list the same gates in the same order as the repository agent guide, name the same prerequisites and state that CI re-runs them.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md`, `AGENTS.md`, `package.json` · Src: [3], [6], project: AGENTS.md
- **[DOCS-HOOKS-MATCH-SCRIPTS] Documented hooks match the hook scripts** — The hook commands quoted in the contribution guide match the pre-commit and commit-message hook scripts in order and content, and any note about bypassing hooks frames it as a discouraged exception rather than a copy-paste default.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/CONTRIBUTING.md`, `.husky/pre-commit`, `.husky/commit-msg` · Src: [6], project: docs/ci-cd.md
- **[DOCS-ISSUE-FORMS-STRUCTURED-REPORTS] Issue forms require structured bug reports** — Each issue form declares a name, a description and at least one required field; the bug form requires reproduction steps, expected and actual behaviour and a version; the issue-template configuration disables blank issues and exposes working contact links.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/ISSUE_TEMPLATE/**` · Src: [9]
- **[DOCS-PULL-REQUEST-TEMPLATE-WORKFLOW] Pull-request template mirrors the enforced workflow** — The pull-request template asks for the linked issue and a description, and its checklist maps one-to-one to the enforced gates, branch and title rules, documentation update and code-of-conduct reading, with no missing and no invented gate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/CONTRIBUTING.md` · Src: [9], [3], project: AGENTS.md

## 4. Environment example

- **[DOCS-ENV-EXAMPLE-SCHEMA-MATCH] Environment example matches the environment schema** — Every variable accepted by the boot-time environment schema appears in the environment example with the same name, shape and default, and every example variable is consumed by the configuration layer; no orphan or missing variable remains.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `env/.env.example`, `src/infrastructure/api/config/schemas/env.schema.ts`, `src/infrastructure/api/config/constants/**` · Src: [3], [6], project: docs/architecture.md §7
- **[DOCS-ENV-VARIABLES-DOCUMENTED] Every environment variable is documented** — Each variable in the environment example carries a comment stating its purpose and, where relevant, its unit, allowed values, default and whether it is a secret, so an operator can configure the API without reading the schema.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `env/.env.example`, `src/infrastructure/api/config/schemas/env.schema.ts` · Src: [3], project: docs/operations.md
- **[DOCS-TRACKED-ENV-SECRETS-ABSENT] Tracked environment files contain no real secrets** — The environment example is a template, the test environment holds test-only values, the local environment file is git-ignored, and no tracked environment file contains a production key, token, private key or HMAC secret.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `env/.env.example`, `env/.env.test`, `.gitignore` · Src: [3], project: docs/security.md §Secrets
- **[DOCS-EDITOR-DEFAULTS-FORMATTING-CONVENTIONS] Editor defaults match repository formatting conventions** — The editor defaults for indentation, end-of-line, charset and final-newline policy per file type equal the formatting rules stated in the repository agent guide and enforced by the linters, including the documented line-length exception for Markdown and JSON.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.editorconfig`, `AGENTS.md`, `eslint.config.ts` · Src: [3], project: AGENTS.md

## 5. API documentation

- **[DOCS-REQUEST-COLLECTION-GUIDE-MATCH] API request collection guide matches the shipped collection** — The request-collection guide's environment list, folder list, setup steps and secret names match the shipped collection, and the guide names the running-server prerequisite and the local base URL.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/bruno.md`, `configs/bruno/Goat It/**` · Src: [3], [10]
- **[DOCS-REQUEST-COLLECTION-ENDPOINT-COVERAGE] Request collection covers every endpoint** — Every controller route has a matching request in the shipped request collection or an explicit documented exclusion, requests use the shared authentication settings and secret variables, and no request hardcodes a credential or a host.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/bruno/Goat It/**`, `src/**/*.controller.ts` · Src: [10], project: docs/bruno.md
- **[DOCS-OPENAPI-SURFACE-REACHABLE-DOCUMENTED] OpenAPI surface is reachable and documented** — The OpenAPI interface is served at the documented path with the documented title and tags, every route and request-response contract is represented, and the documentation states whether the interface is environment-gated; a documentation route left open on every environment is recorded as a known decision rather than left implicit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `docs/*.md` · Src: [11], project: docs/security.md §Swagger
- **[DOCS-API-CONTRACT-ROUTE-TABLE-MATCH] API contract route table matches the controllers** — The API contract document's route table lists every method, path, controller, authentication requirement and success status exactly as the controller declarations define them; adding, moving or removing a route updates the table and its authentication column in the same change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md`, `src/**/*.controller.ts` · Src: [11], project: docs/api-contract.md
- **[DOCS-API-CONTRACT-LIMITATIONS-CURRENT] Known limitations in the API contract stay current** — Every gap listed as a known limitation in the API contract document still applies to the code, and a fixed gap is removed from the list in the same change.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `src/infrastructure/api/server/cors/**` · Src: [11], project: docs/api-contract.md

## 6. Developer experience

- **[DOCS-REPOSITORY-SCRIPTS-DOCUMENTED-DISCOVERABLE] Every repository script is documented and discoverable** — Every package script has a one-line purpose somewhere a contributor can find it, internal scripts are marked internal, and script names follow the repository's verb-object naming convention with one verb per action.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `README.md`, `.github/CONTRIBUTING.md`, `scripts/README.md`, `docs/*.md` · Src: [3], [8]
- **[DOCS-DECISIONS-AMENDED-CODE-CHANGE] Documented decisions are amended with the code change** — A diff that changes code or configuration so that a documented decision no longer holds updates the decision record in the same diff, marks a reversed decision as superseded and never leaves a document contradicting the code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md`, `.github/CONTRIBUTING.md` · Src: [7], project: AGENTS.md
- **[DOCS-CHANGELOG-GENERATED-STRUCTURALLY-STABLE] Changelog is generated and structurally stable** — The changelog lists releases newest first with semantic versions, compare links and ISO dates, groups entries by the commit types configured for release automation, and groups dependency bumps rather than duplicating them per package.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `CHANGELOG.md`, `configs/semantic-release/**` · Src: [4], [5], [6]
- **[DOCS-SECURITY-FIXES-NAMED-RELEASE-NOTES] Security fixes are named in release notes** — When a release fixes a known vulnerability (CVE or GHSA) in the app or a shipped dependency, the changelog section and the release body name the vulnerability identifier; no security release is published as an unlabelled dependency bump.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [3], [4]
- **[DOCS-DOCUMENTATION-BEHAVIOUR-SYNC] Documentation moves with the behaviour it describes** — A diff that adds, renames or removes a script, environment variable, config path, route, workflow or documented behaviour updates every document that mentions it in the same diff.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `README.md`, `.github/CONTRIBUTING.md`, `scripts/README.md`, `docs/*.md`, `package.json` · Src: [3], [8], project: AGENTS.md
- **[DOCS-MACHINE-READABLE-VERSIONS-CITED] Machine-readable versions are cited, not copied** — Maintained documentation never restates exact tool, dependency or container-image versions that already have a single machine-readable source in the repository; it names the source file and field instead. Major-version stack descriptors in a scope paragraph are allowed, as are version values that are the subject of the document, such as security override pins, advisory ranges, container pinning records, changelog evidence and audit snapshots.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/**`, `README.md`, `packages/schemas/README.md`, `.github/*.md`, `AGENTS.md` · Src: [12], [13], project: docs/dependencies.md
- **[DOCS-SCRIPT-LAYOUT-HEADER-CONVENTIONS] Script layout and header conventions are documented** — The repository-scripts guide documents the purpose-folder taxonomy, the description header for shell and TypeScript entries, the unit-folder rule for multi-file scripts, the fixture exemption and the guard and shell-lint commands; the package-scripts guide links to it and the architecture guide names the script folders.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/README.md`, `docs/scripts.md`, `docs/architecture.md`, `AGENTS.md` · Src: project: docs/scripts.md, project: scripts/README.md, project: AGENTS.md

## Sources

[1] GitHub Docs — Creating a default community health file: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file (fetched 2026-11-04)
[2] GitHub Docs — About the repository README file: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes (fetched 2026-11-04)
[3] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[4] Keep a Changelog 1.1.0: https://keepachangelog.com/en/1.1.0/ (fetched 2026-11-04)
[5] Semantic Versioning 2.0.0: https://semver.org/ (fetched 2026-11-04)
[6] Conventional Commits 1.0.0: https://www.conventionalcommits.org/en/v1.0.0/ (fetched 2026-11-04)
[7] ADR Templates (Nygard, MADR 4.0.0): https://adr.github.io/adr-templates/ (fetched 2026-11-04)
[8] Diátaxis — Towards a theory of quality in documentation: https://diataxis.fr/quality/ (fetched 2026-11-04)
[9] GitHub Docs — About issue and pull request templates: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates (fetched 2026-11-04)
[10] Bruno — Documentation: https://docs.usebruno.com/ (fetched 2026-11-04)
[11] OpenAPI Specification: https://spec.openapis.org/oas/latest.html (fetched 2026-11-04)
[12] Renovate — nodenv manager: https://docs.renovatebot.com/modules/manager/nodenv/ (fetched 2026-12-04)
[13] pnpm — Settings (nodeVersion): https://pnpm.io/settings (fetched 2026-12-04)
[14] pnpm — run command: https://pnpm.io/cli/run (fetched 2026-12-16)
[15] pnpm — pm command: https://pnpm.io/cli/pm (fetched 2026-12-16)
[16] pnpm — install command: https://pnpm.io/cli/install (fetched 2026-12-16)
[17] pnpm — test command: https://pnpm.io/cli/test (fetched 2026-12-16)
