# DOCS — Documentation & developer experience

Human-facing documentation and contributor experience of the Goat It web game: the GitHub community health files (README, contributing guide, code of conduct, license, issue forms, pull request template), drift between documentation and the real configuration (commands, counts, versions, paths, links), decision records, the generated developer changelog and the localized end-user changelog, first-run onboarding with the Goat It API sandbox and script discoverability, and the documentation of contribution conventions (branch names, Conventional Commits, Git hooks, local gates, pull request expectations).

The professional bar is documentation that a new contributor can follow without help, that cannot silently drift from the code, and whose decisions carry their reasoning. The platinum aims at the end of the category raise the bar beyond conformance: documentation organized by reader need and a single navigable index of decisions.

**Decision doc:** `.github/CONTRIBUTING.md` (section `## GOAT audit decisions`).

**Not in this category:** `.env.example` ↔ runtime-config parity, Node/pnpm version parity across config files → PLAT · `SECURITY.md`, private vulnerability reporting → SEC · `AGENTS.md` and agent tooling accuracy → AGENT · release automation, tags, rulesets, CODEOWNERS, hook and commitlint enforcement, release-process documentation → CICD · end-user changelog locale parity and translation quality → I18N · changelog claims matching game behaviour → LOGIC · operational runbooks → OPS · test-guide drift against test configuration → TEST · third-party license inventory → SUP / PRIV. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Community health files](#1-community-health-files)
- [2. Docs and config drift](#2-docs-and-config-drift)
- [3. Decision records](#3-decision-records)
- [4. Changelogs](#4-changelogs)
- [5. Developer experience](#5-developer-experience)
- [6. Contribution conventions documentation](#6-contribution-conventions-documentation)
- [7. Platinum aims](#7-platinum-aims)
- [Sources](#sources)

## 1. Community health files

- **[DOCS-README-PURPOSE-AND-ENTRY-POINTS] README states purpose and entry points** — The first screen of the README names the product and gives a one-sentence, jargon-free purpose describing what a player does, and the README has a heading or explicit link for install, development run, unit and acceptance tests, build and deploy, and architecture, and links the releases page, issue tracker, contributing guide, code of conduct and license.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md` · Src: [2], [3]
- **[DOCS-README-PREREQUISITES-MATCH-TOOLCHAIN] README prerequisites match the toolchain** — The README installation section names the Node.js version source, the package manager declared in the manifest and the container runtime required for the API sandbox, and recommends no alternative package manager for commands whose lockfile belongs to the declared one.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `package.json`, `configs/node/.node-version` · Src: [2], [3]
- **[DOCS-BADGES-AND-LINKS-LIVE] Badges and external links are live** — Every badge and external link in the README resolves with HTTP 200 and no invalid image, the live-demo URL serves the current production release, workflow badges target existing workflows, the release badge shows the latest tag, the license badge matches the license file and no badge is repeated without reason.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [2]
- **[DOCS-HEALTH-CONTACTS-CONSISTENT] Community health contacts are real and consistent** — Exactly one contributing guide exists in a GitHub-recognized location, every link to it targets that location, the code of conduct names a working reporting channel equal to the one quoted in the contributing guide, and the README or contributing guide offers at least two contact means with an expected response time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/config.yml`, `README.md` · Src: [1], [10]
- **[DOCS-CONTRIBUTION-FLOW-CONSISTENT] Contribution flow is consistent everywhere** — The contributing guide, the README, the pull request template and the pull request creation script agree on the branching flow defined by the repository's branching decision, and no document instructs opening a pull request against the release branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `README.md`, `scripts/create-pull-request.sh` · Src: [3], [10]
- **[DOCS-ISSUE-TEMPLATES-ACTIONABLE] Issue templates collect actionable data** — Each issue form declares a name, a description and at least one required field, the bug form requires reproduction steps, expected and actual behaviour, version or commit and browser or device, and the template configuration sets blank-issue behaviour explicitly with contact links that resolve on the default branch.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/ISSUE_TEMPLATE/config.yml` · Src: [10]
- **[DOCS-PR-TEMPLATE-MIRRORS-GATES] PR template checklist mirrors the enforced gates** — The pull request template asks for the linked issue and a description, and its checklist maps one-to-one to the gates that CI and the agent instructions enforce, with no gate missing and no listed gate that does not exist.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/PULL_REQUEST_TEMPLATE.md` · Src: [10], [3], project: AGENTS.md
- **[DOCS-LICENSE-DECLARED-CONSISTENTLY] Project license is declared consistently** — The license file, the manifest license field, the README license section and the README license badge name the same license and copyright holder.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `LICENSE`, `package.json`, `README.md` · Src: [3], [1]

## 2. Docs and config drift

- **[DOCS-COMMANDS-AND-SCRIPTS-REAL] Documented commands and scripts are real** — Every package script quoted in the README, the contributing guide and the docs exists verbatim in the manifest, every script has a one-line description or is explicitly listed as internal, script names follow one naming scheme with one verb per action, and every advertised IDE run configuration invokes an existing script with an equivalent command-line form documented.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `README.md`, `.github/CONTRIBUTING.md`, `docs/*.md`, `package.json` · Src: [3], [9]
- **[DOCS-VERSIONS-AND-NUMBERS-MATCH] Documented versions and numbers match the source** — Framework and tool versions in prose equal the major.minor in the manifest and lockfile, every number stated in prose equals the value recomputed from the configuration or content it describes, and no stale range or major version remains.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `docs/*.md`, `package.json` · Src: [9]
- **[DOCS-PATHS-AND-ANCHORS-RESOLVE] Paths, anchors and doc reachability resolve** — Every backticked repository path and relative Markdown link in the README, the contributing guide and the docs points to an existing file or directory, every fragment matches an existing heading, and each maintained doc is linked from the README, the contributing guide or the useful-docs list of the agent instructions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `.github/CONTRIBUTING.md`, `docs/*.md` · Src: [2], [9]
- **[DOCS-SPECIALIST-DOCS-LINKED-NOT-DUPLICATED] Specialist docs are linked, not duplicated** — When the README or the contributing guide touches a topic owned by a specialist doc, it links that doc instead of restating its rules, any unavoidable restatement is identical to the source, and the architecture guide describes top-level directories that match the tree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `.github/CONTRIBUTING.md`, `docs/*.md` · Src: [9], project: docs/architecture.md
- **[DOCS-UPDATED-IN-SAME-CHANGE] Docs are updated in the same change** — When a diff adds, renames or removes a package script, an environment variable, a configuration path, a route, a workflow or a documented behaviour, the docs that mention it are updated in the same diff.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `README.md`, `.github/CONTRIBUTING.md`, `docs/*.md` · Src: [9], project: .github/CONTRIBUTING.md, project: .github/PULL_REQUEST_TEMPLATE.md
- **[DOCS-EXECUTABLE-INVOCATIONS-RUN] Documented executable invocations run** — Every one-off package executor invocation quoted in the README, the contributing guide and the docs runs with the installed tool versions and accepts every flag it names, with no removed flag, renamed binary or missing peer.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [3], [9]

## 3. Decision records

- **[DOCS-DECISION-RECORDS-SHOW-REASONING] Decision records follow the template and show reasoning** — Every entry in a GOAT audit decisions section follows the record template defined in the decision doc, every other documented decision states its date or originating issue, the decision, the rationale and its consequences, and decisions that constrain architecture or product behaviour record at least two considered options with their trade-offs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md`, `.github/CONTRIBUTING.md` · Src: [7]
- **[DOCS-REVERSED-DECISIONS-SUPERSEDED] Reversed decisions are superseded explicitly** — When a diff changes code or configuration so that a documented decision no longer holds, the same diff marks the record superseded, revised or removed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md` · Src: [7]

## 4. Changelogs

- **[DOCS-CHANGELOG-STRUCTURE-STABLE] Changelog structure is complete and stable** — The developer changelog lists releases newest first, each with a SemVer version without prefix, a compare link and an ISO-8601 date, uses only the change-type headings defined by the release configuration with breaking changes in their own section, and groups dependency bumps once per release.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `CHANGELOG.md` · Src: [4], [5]
- **[DOCS-SECURITY-FIXES-NAMED-IN-RELEASES] Security fixes are named in release notes** — When a release fixes a publicly known vulnerability in the app or a shipped dependency, its changelog section and its GitHub release body name the CVE or GHSA identifier.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3], [4]
- **[DOCS-USER-CHANGELOG-EXISTS-EXPLAINED] End-user changelog exists and is explained** — Every minor or major release from the first end-user-changelog release onward has a French end-user changelog entry whose frontmatter version and ISO date match the developer changelog heading, and the README or contributing guide explains how the developer changelog is generated, how the end-user changelog is written before each release and where players see it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/*/changelog/*.md`, `CHANGELOG.md` · Src: [4], [12]
- **[DOCS-USER-CHANGELOG-WRITTEN-FOR-PLAYERS] End-user changelog is written for players** — Each end-user changelog entry describes user-visible impact under the fixed sections of new features, improvements and fixes with a player-facing title and description, and contains no commit hash, pull request number, package name or developer jargon.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/*/changelog/*.md` · Src: [4], [3]

## 5. Developer experience

- **[DOCS-FRESH-CLONE-REACHES-RUNNING-APP] Fresh clone reaches a running app** — On a fresh clone, following only the README yields a working development server against the API sandbox, and the README documents the sandbox lifecycle scripts, the sandbox URL matching the compose file and the example environment file, and the one-time preparation that acceptance tests require, with no undocumented manual step.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3]
- **[DOCS-ENV-VARIABLES-DOCUMENTED] Environment variables are documented for operators** — Every variable in the example environment file carries a purpose comment, the example file or the security doc states for each variable whether it is required, its default, its allowed values and whether it is a secret, and the README container run example lists exactly the variables required at runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `envs/.env.example`, `docs/security.md`, `README.md` · Src: [3]
- **[DOCS-EDITORCONFIG-AGREES-WITH-LINTERS] Editor configuration agrees with linters** — The editor configuration's indentation, end-of-line, charset, maximum line length and final-newline policy per file type equal the linter settings and the formatting rules stated in the agent instructions.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.editorconfig`, `eslint.config.ts`, `oxlint.config.jsonc` · Src: [3], project: AGENTS.md

## 6. Contribution conventions documentation

- **[DOCS-BRANCH-PATTERN-EQUALS-VALIDATOR] Documented branch pattern equals the validator** — The branch-name pattern and type list in the contributing guide are identical to the pattern enforced by the branch-name validator, and the documented examples pass or fail it as labelled.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/CONTRIBUTING.md`, `configs/validate-branch-name/**` · Src: [3], [6]
- **[DOCS-COMMIT-HOOK-GATE-RULES-EQUAL-ENFORCED] Documented commit, hook and gate rules equal the enforced ones** — The commit types, header format, breaking-change syntax and pull request title rule in the contributing guide match the resolved commit lint rules, the quoted hook commands equal the hook scripts, the local and CI gate lists name the gates of the agent instructions in order with their prerequisites, and any documentation of hook bypass states that CI re-runs the same checks and frames bypass as an exception.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/CONTRIBUTING.md`, `configs/commitlint/**` · Src: [6]
- **[DOCS-PR-EXPECTATIONS-CONSISTENT] PR expectations are stated and consistent** — The contributing guide and the pull request template agree on pull request size, description, linked issue and evidence, including screenshots and an accessibility note for UI changes.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md` · Src: [3]

## 7. Platinum aims

- **[DOCS-AIM-DOCS-ORGANIZED-BY-READER-NEED] Docs organized by reader need** — Each maintained doc serves one documentation mode (tutorial, how-to guide, reference or explanation) and none mixes modes within a single section.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Look: `docs/*.md`, `README.md` · Src: [9]
- **[DOCS-AIM-DECISION-INDEX-NAVIGABLE] Decisions are listed in one navigable index** — A single index lists every recorded decision with its status and date and links each record, and superseded records link their successors.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `docs/*.md`, `.github/CONTRIBUTING.md` · Src: [7]

## Sources

[1] GitHub Docs: Creating a default community health file — https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file — fetched 2026-10-31 (undated live docs)
[2] GitHub Docs: About the repository README file — https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes — fetched 2026-10-31 (undated live docs)
[3] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (version-less live criteria)
[4] Keep a Changelog 1.1.0 — https://keepachangelog.com/en/1.1.0/ — fetched 2026-10-31 (spec 1.1.0)
[5] Semantic Versioning 2.0.0 — https://semver.org/ — fetched 2026-10-31 (SemVer 2.0.0)
[6] Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/ — fetched 2026-10-31 (v1.0.0)
[7] ADR Templates (Nygard, MADR 4.0.0) — https://adr.github.io/adr-templates/ — fetched 2026-10-31 (page updated 2026-07-07; MADR 4.0.0)
[9] Diátaxis: Towards a theory of quality in documentation — https://diataxis.fr/quality/ — fetched 2026-10-31 (undated)
[10] GitHub Docs: About issue and pull request templates — https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates — fetched 2026-10-31 (undated live docs)
[12] Opquast Digital Quality Framework, Rules — https://checklists.opquast.com/en/web-quality-assurance/ — fetched 2026-10-31 (Version 5, 2025-2030, 245 rules)
