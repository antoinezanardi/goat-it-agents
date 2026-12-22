# DOCS — Documentation & developer experience

Human-facing documentation and contributor experience of the Goat It web game: the GitHub community health files (README, contributing guide, code of conduct, license, issue forms, pull request template), drift between documentation and the real configuration (commands, counts, versions, paths, links), decision records, the generated developer changelog and the localized end-user changelog, first-run onboarding with the Goat It API sandbox and script discoverability, and the documentation of contribution conventions (branch names, Conventional Commits, Git hooks, local gates, pull request expectations).

The professional bar is documentation that a new contributor can follow without help, that cannot silently drift from the code, and whose decisions carry their reasoning.

**Decision doc:** `.github/CONTRIBUTING.md` (section `## GOAT audit decisions`).

**Not in this category:** `.env.example` ↔ runtime-config parity, Node/pnpm version parity across config files → PLAT · `SECURITY.md`, private vulnerability reporting → SEC · `AGENTS.md` and agent tooling accuracy → AGENT · release automation, tags, rulesets, CODEOWNERS, hook and commitlint enforcement, release-process documentation → CICD · end-user changelog locale parity and translation quality → I18N · changelog claims matching game behaviour → LOGIC · operational runbooks → OPS · test-guide drift against test configuration → TEST · third-party license inventory → SUP / PRIV. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Changelogs and release notes](#1-changelogs-and-release-notes)
- [2. Developer experience](#2-developer-experience)
- [3. README and onboarding](#3-readme-and-onboarding)
- [4. Contribution workflow and community health](#4-contribution-workflow-and-community-health)
- [5. Documentation drift](#5-documentation-drift)
- [6. Decision records](#6-decision-records)
- [Sources](#sources)

## 1. Changelogs and release notes

- **[DOCS-USER-CHANGELOG-EXISTS-EXPLAINED] End-user changelog exists and is explained** — Every minor or major release from the first end-user-changelog release onward has a French end-user changelog entry whose frontmatter version and ISO date match the developer changelog heading, and the README or contributing guide explains how the developer changelog is generated, how the end-user changelog is written before each release and where players see it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/*/changelog/*.md`, `CHANGELOG.md` · Src: [2], [4]
- **[DOCS-USER-CHANGELOG-WRITTEN-FOR-PLAYERS] End-user changelog is written for players** — Each end-user changelog entry describes user-visible impact under the fixed sections of new features, improvements and fixes with a player-facing title and description, and contains no commit hash, pull request number, package name or developer jargon.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/*/changelog/*.md` · Src: [2], [1]

## 2. Developer experience

- **[DOCS-IDE-RUN-CONFIGURATIONS-RESOLVE] IDE run configurations resolve** — Every advertised IDE run configuration invokes an existing script, with an equivalent command-line form documented.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `README.md`, `.github/CONTRIBUTING.md`, `docs/*.md`, `package.json` · Src: [1], [3]

## 3. README and onboarding

- **[DOCS-README-DELIVERY-COMMUNITY-LINKS] The README covers delivery and community links** — The first screen describes what a player does, and the README has a heading or explicit link for unit and acceptance tests, build and deploy and architecture, and links the releases page, issue tracker, contributing guide, code of conduct and licence.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md` · Src: [7], [1]

## 4. Contribution workflow and community health

- **[DOCS-NO-CONTRIBUTION-TO-RELEASE-BRANCH] No document sends contributions to the release branch** — No document instructs opening a pull request against the release branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `README.md`, `scripts/create-pull-request.sh` · Src: [1], [8]
- **[DOCS-BUG-FORM-CLIENT-ENVIRONMENT] The bug form asks for the browser or device** — The bug form requires the version or commit and the browser or device.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/ISSUE_TEMPLATE/config.yml` · Src: [8]

## 5. Documentation drift

- **[DOCS-PROSE-VERSIONS-MATCH-MANIFEST] Versions in prose match the manifest** — Framework and tool versions in prose equal the major.minor in the manifest and lockfile.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `docs/*.md`, `package.json` · Src: [3]

## 6. Decision records

- **[DOCS-ARCHITECTURE-DECISION-LOG-COMPLETE] Every significant architecture decision is recorded** — Every significant architecture decision has a dated record following a standard template, and a superseded record stays in the log with a link to its replacement.
  Evidence: `manual` · Diff: ✗ · Severity: low · Look: `docs/architecture.md` · Src: [5], [6], project: docs/architecture.md

## Sources

[1] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (version-less live criteria)
[2] Keep a Changelog 1.1.0 — https://keepachangelog.com/en/1.1.0/ — fetched 2026-10-31 (spec 1.1.0)
[3] Diátaxis: Towards a theory of quality in documentation — https://diataxis.fr/quality/ — fetched 2026-10-31 (undated)
[4] Opquast Digital Quality Framework, Rules — https://checklists.opquast.com/en/web-quality-assurance/ — fetched 2026-10-31 (Version 5, 2025-2030, 245 rules)
[5] ADR GitHub organization — homepage — https://adr.github.io/ — fetched 2026-10-31 (current)
[6] ADR GitHub organization — ADR Templates — https://adr.github.io/adr-templates/ — fetched 2026-10-31 (updated 2026-07-07)
[7] GitHub Docs: About the repository README file — https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes — fetched 2026-10-31 (undated live docs)
[8] GitHub Docs: About issue and pull request templates — https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates — fetched 2026-10-31 (undated live docs)
