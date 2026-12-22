# DOCS — Documentation & developer experience

Scope: human-facing documentation and contributor experience — the maintained documentation set and its registration, onboarding path and command truth, contribution workflow and community health files, environment example, API and request documentation, decision records, changelog quality and script discoverability.

The professional bar: documentation matches the repository as it exists today, every documented command and procedure works from a fresh clone, machine-readable sources are cited rather than copied, and behavior changes update their documents in the same change.

**Decision doc:** `.github/CONTRIBUTING.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** `.opencode/**`, `AGENTS.md` and Copilot instruction accuracy → AGENT · security policy and vulnerability disclosure content → SEC · CI workflows, required checks and release automation → CICD · test-guide drift against test configuration and spec layout → TEST · environment-variable runtime behaviour and Node/pnpm parity across configs → PLAT · dependency licence inventory → SUP · code comments and docstrings → CODE

## Contents

- [1. API documentation](#1-api-documentation)
- [2. README and onboarding](#2-readme-and-onboarding)
- [3. Contribution workflow and community health](#3-contribution-workflow-and-community-health)
- [4. Environment documentation](#4-environment-documentation)
- [5. Documentation drift](#5-documentation-drift)
- [6. Developer experience](#6-developer-experience)
- [Sources](#sources)

## 1. API documentation

- **[DOCS-REQUEST-COLLECTION-GUIDE-MATCH] API request collection guide matches the shipped collection** — The request-collection guide's environment list, folder list, setup steps and secret names match the shipped collection, and the guide names the running-server prerequisite and the local base URL.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/bruno.md`, `configs/bruno/Goat It/**` · Src: [1], [2]
- **[DOCS-REQUEST-COLLECTION-ENDPOINT-COVERAGE] Request collection covers every endpoint** — Every route of the documented route inventory has a matching request in the shipped request collection or an explicit documented exclusion, and no request targets a removed route.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/bruno/Goat It/**`, `src/**/*.controller.ts` · Src: [2], project: docs/bruno.md
- **[DOCS-OPENAPI-SURFACE-REACHABLE-DOCUMENTED] OpenAPI surface is reachable and documented** — The OpenAPI interface is served at the documented path with the documented title and tags, every route and request-response contract is represented, and the documentation states whether the interface is environment-gated; a documentation route left open on every environment is recorded as a known decision rather than left implicit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `docs/*.md` · Src: [3], project: docs/security.md §Swagger
- **[DOCS-API-CONTRACT-LIMITATIONS-CURRENT] Known limitations in the API contract stay current** — Every gap listed as a known limitation in the API contract document still applies to the code, and a fixed gap is removed from the list in the same change.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `src/infrastructure/api/server/cors/**` · Src: [3], project: docs/api-contract.md

## 2. README and onboarding

- **[DOCS-REQUEST-COLLECTION-SHARED-AUTH-SETTINGS] Collection requests use shared authentication settings** — Requests of the shipped request collection use the shared authentication settings and secret variables, and no request hardcodes a credential or a host.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/bruno/Goat It/**`, `src/**/*.controller.ts` · Src: [2], project: docs/bruno.md
- **[DOCS-README-RELEASE-ENTRY-POINT] The README links the releases** — The README provides or links an explicit section for releases.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md` · Src: [4], [1]
- **[DOCS-FRESH-CLONE-MAINTAINER-CONFIRMATION] The maintainer confirms the fresh-clone onboarding** — Following only the onboarding document (install, environment file, database, development command) in an isolated fresh clone yields a running development server on the documented host and port, every prerequisite and manual step being written down, including the container start command for the acceptance database; the maintainer performs the check and records the confirmation.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [4], [1], project: README.md

## 3. Contribution workflow and community health

- **[DOCS-CONTRIBUTION-RELEASE-BRANCH-RELEASE-ONLY] The release branch receives only release pull requests** — The contribution guide, onboarding document, pull-request template and pull-request helper script agree that contributions branch from the integration branch and open pull requests against it, while the release branch receives only release pull requests; no document instructs a pull request to the release branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `README.md`, `scripts/**` · Src: [1], [5], project: docs/ci-cd.md

## 4. Environment documentation

- **[DOCS-ENV-EXAMPLE-COMMENTS-SELF-SUFFICIENT] The example comments configure without the schema** — Each variable in the environment example carries a comment stating its purpose and, where relevant, its unit, allowed values, default and whether it is a secret, so an operator can configure the API without reading the schema.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `env/.env.example`, `src/infrastructure/api/config/schemas/env.schema.ts` · Src: [1], project: docs/operations.md

## 5. Documentation drift

- **[DOCS-MACHINE-READABLE-VERSIONS-CITED] Versions are cited from their source** — Maintained documentation never restates exact tool, dependency or container-image versions that already have a single machine-readable source in the repository; it names the source file and field instead. Major-version stack descriptors in a scope paragraph are allowed, as are version values that are the subject of the document, such as security override pins, advisory ranges, container pinning records, changelog evidence and audit snapshots.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/**`, `README.md`, `packages/schemas/README.md`, `.github/*.md`, `AGENTS.md` · Src: [6], [7], project: docs/dependencies.md

## 6. Developer experience

- **[DOCS-SCRIPT-GUIDE-PURPOSE-TAXONOMY] The scripts guide documents its conventions** — The repository-scripts guide documents the purpose-folder taxonomy, the description header for shell and TypeScript entries, the unit-folder rule for multi-file scripts, the fixture exemption and the guard and shell-lint commands.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/README.md`, `docs/scripts.md`, `docs/architecture.md`, `AGENTS.md` · Src: project: docs/scripts.md, project: scripts/README.md, project: AGENTS.md

## Sources

[1] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[2] Bruno — Documentation: https://docs.usebruno.com/ (fetched 2026-11-04)
[3] OpenAPI Specification: https://spec.openapis.org/oas/latest.html (fetched 2026-11-04)
[4] GitHub Docs — About the repository README file: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes (fetched 2026-11-04)
[5] GitHub Docs — About issue and pull request templates: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates (fetched 2026-11-04)
[6] Renovate — nodenv manager: https://docs.renovatebot.com/modules/manager/nodenv/ (fetched 2026-12-04)
[7] pnpm — Settings (nodeVersion): https://pnpm.io/settings (fetched 2026-12-04)
