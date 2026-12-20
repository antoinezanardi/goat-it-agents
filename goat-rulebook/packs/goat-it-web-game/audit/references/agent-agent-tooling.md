# AGENT — AI-agent tooling hygiene

Hygiene of the AI-agent tooling that builds and reviews the Goat It web game: the root agent guide, the canonical OpenCode V2 agents, skills and commands under `.opencode/agents/**`, `.opencode/skills/**` and `.opencode/commands/**`, the repository OpenCode configuration and V2 permission model, the managed read-only Goat Rulebook under `.opencode/goat-rulebook/**`, the provenance lock file `.opencode/goat-it-agents.lock.json`, the vendor instruction surfaces, and the GOAT audit references themselves. The bar: every instruction an agent reads is true for this repository today, every cross-reference resolves, every tag family and reference file matches its definition, V2 permissions enforce each agent's role (only the mutation operator stages, commits or pushes; nothing destructive), and no agent rule contradicts `docs/`.

Platinum aims add two reach targets (shared-rule referencing and automated permission validation); aims are not part of conformance.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** human documentation drift (README, CONTRIBUTING, `docs/**` accuracy, docs index) → DOCS · CI workflows, PR checks and repository settings (including CodeRabbit review gating) → CICD · OpenCode plugin and skill package supply chain → SUP · placement of application files → ARCH · lint and TypeScript rules → CODE · test conventions content and test strategy → TEST · secrets in code or config → SEC. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. AGENTS.md accuracy](#1-agentsmd-accuracy)
- [2. Skills, commands and agents registration](#2-skills-commands-and-agents-registration)
- [3. Cross-references and tags](#3-cross-references-and-tags)
- [4. Checklist drift](#4-checklist-drift)
- [5. Permission sanity](#5-permission-sanity)
- [6. Consistency between agent rules and docs](#6-consistency-between-agent-rules-and-docs)
- [7. Platinum aims](#7-platinum-aims)
- [Sources](#sources)

## 1. AGENTS.md accuracy

- **[AGENT-ROOT-AGENT-GUIDE-CANONICAL-SECTIONS] Root agent guide carries the canonical sections** — One plain-Markdown root agent guide covers project overview and structure, build/run commands, lint/typecheck/test commands (including how to run a single test), code style and conventions, and commit/PR rules, and no competing root instruction file carries a different rule set.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `AGENTS.md` · Src: [1], [7]

## 2. Skills, commands and agents registration

- **[AGENT-SKILL-FRONTMATTER-VALID] Skill frontmatter is valid** — Every installed skill entry point starts with YAML frontmatter whose `name` equals its folder, is 1–64 characters, matches the kebab-case identifier format and is unique across the skills tree, and whose non-empty `description` of 1–1,024 characters states what the skill does and when to use it, opening with a third-person `Use when …` trigger and never an imperative or an internal label (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.opencode/skills/**` · Src: [2], [3]
- **[AGENT-LOCKFILE-ENTRIES-RESOLVE] Lock file entries resolve** — Every managed file recorded in the adaptation lock file exists with its recorded content hash, and locally authored skills are absent from the lock file.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/goat-it-agents.lock.json`, `.opencode/skills/**` · Src: [2], project: .opencode/goat-it-agents.lock.json
- **[AGENT-GUIDE-LISTS-MATCH-INSTALLED] Root guide lists match installed definitions** — The root agent guide lists every installed command with a one-line purpose, names every installed agent, lists the installed skills in alphabetical order, and names no command, agent or skill absent from the installed set or an OpenCode built-in.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.opencode/commands/*.md`, `.opencode/agents/*.md`, `.opencode/skills/**` · Src: [1], [4], [6]
- **[AGENT-FRONTMATTER-VALID-OPENCODE-V2] Agent frontmatter is valid for OpenCode V2** — Every agent definition has a `description` and a `mode` of `primary`, `subagent` or `all`, uses `steps` and no deprecated `maxSteps` or `tools`, sets `hidden` only on subagents, and grants tool permissions, including `question`, `todowrite`, `webfetch`, `websearch` and `doom_loop`, only as entries of the V2 `permissions` array of `{action, resource, effect}` with `shell` and `subagent` controls, never through a per-tool pattern object (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/agents/*.md` · Src: [4], [5]

## 3. Cross-references and tags

- **[AGENT-CROSS-REFERENCES-RESOLVE] Cross-references resolve** — Every skill, agent, subagent, slash command, section number, step number and GOAT check ID named in the root agent guide, an agent, a command, the OpenCode configuration or an installed skill resolves to an existing file, heading, step or active check line (or an OpenCode built-in); a decision note for a removed check marks the ID as removed and is exempt; the configured default agent is a primary agent (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `AGENTS.md`, `.opencode/agents/*.md`, `.opencode/commands/*.md`, `opencode.json` · Src: [4], [6], [8]
- **[AGENT-RULE-TAG-FAMILIES-MATCH-LINT] Rule-tag families match the lint commands** — The tag families cited by the final-reviewer, orchestrator and plan-writer agents equal the families defined in the lint commands for unit and acceptance tests, plus GOAT check IDs, and no undefined tag is cited.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.opencode/agents/final-reviewer.md`, `.opencode/agents/orchestrator.md`, `.opencode/agents/plan-writer.md`, `.opencode/commands/lint-*-tests.md` · Src: project: AGENTS.md

## 4. Checklist drift

- **[AGENT-CITED-PATHS-SCRIPTS-EXIST] Paths and scripts cited in agent files exist** — Every repository path, glob, file suffix and package script cited in the root agent guide, agents, commands and locally authored skills exists verbatim in the repository or in `package.json` `scripts`, or is declared future by the category index (diff triggers and planned decision docs), with no stale script name, moved file or removed directory.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.opencode/agents/*.md`, `.opencode/commands/*.md`, `package.json` · Src: [1], project: AGENTS.md
- **[AGENT-RESTATED-FACTS-MATCH-REPO] Restated repository facts match the repo** — Facts restated in agent prompts, commands and locally authored skills equal the repository: the Vitest project names equal the Vitest configuration, the locale list equals the shipped locales, the coverage threshold equals the Vitest `thresholds` setting, and the spec classification types listed by the final-reviewer equal the classification tables of the lint commands.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/commands/*.md`, `.opencode/agents/final-reviewer.md`, `configs/vitest/vitest.config.ts` · Src: project: AGENTS.md, project: docs/unit-testing.md
- **[AGENT-GOAT-REFERENCES-STAY-HEALTHY] GOAT references stay healthy** — Every backticked glob in a `Look:` field of the managed audit references matches at least one tracked path and every URL of their `## Sources` lists resolves to a final 2xx after redirects; each dead glob or link is reported with its check ID or source number.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: project: .opencode/goat-rulebook/audit/index.md §11
- **[AGENT-REFERENCE-FORMAT-IDS-CONSISTENT] GOAT reference files keep the format and consistent IDs** — Every check in the audit references uses the documented check-line format with its metadata in the documented order, carries a unique slug ID within its category, uses `Diff: ✓` only with `Evidence: static`, resolves every `Src: [n]` in the file `## Sources` and cites every source, has `## Contents` when long, and matches the category index of the managed audit pack for its Core marks and totals; every check ID cited by agents, commands and templates resolves to an active check line.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: project: .opencode/goat-rulebook/audit/index.md §4

## 5. Permission sanity

- **[AGENT-VCS-MUTATIONS-DENIED-NON-OPERATOR] Commit and push are denied outside the operator** — The V2 shell permissions deny `git add`, `git commit` and `git push` with patterns that match the bare commands as well as the argument forms, no later agent rule re-allows them, and only the dedicated mutation operator is instructed to stage, commit or push; every other agent prompt and command delegates these mutations to it, with branch creation the sole allowed exception (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `opencode.json`, `.opencode/agents/*.md` · Src: [5], project: docs/architecture.md §10
- **[AGENT-PERMISSIONS-SOUND-EVERY-AGENT] Permissions are sound for every agent** — For every agent, the effective shell rules start with an ask-or-deny catch-all so no unmatched command falls back to a permissive default; each broad allow (`gh`, `curl`, `sed`, `git`, `docker compose`) is followed by denials of its mutating or destructive forms or is narrowed to read-only subcommands; every command, tool or subagent a prompt requires is allowed or prompted; every subagent block starts with a wildcard deny and allows only the subagents the prompt dispatches; and no agent allows reading environment files other than `*.env.example`, the same paths being denied to broad shell readers (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `opencode.json`, `.opencode/agents/*.md` · Src: [5], [4]
- **[AGENT-EDIT-SCOPE-MATCHES-ROLE] Edit scope matches the agent role** — Review and documentation-fetch agents deny edits; design and planning agents restrict edits to a wildcard deny plus their output directories; only implementation-role agents hold unrestricted project edits; and the goat-auditor edits only the audit output directory, the decision docs named by the category index and the root agent guide, with its shell block ending in the destructive-form denials, the single advisory publication allow placed after them and the environment-file reader guards last (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/agents/*.md` · Src: [4], project: docs/architecture.md §10

## 6. Consistency between agent rules and docs

- **[AGENT-FILE-CHANGERS-READ-ARCHITECTURE] File-changing agents consult the architecture guide** — Every agent, skill and command that can plan, create, edit or move project files instructs reading `docs/architecture.md` before that work, and none restates a placement rule that differs from it.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.opencode/agents/*.md`, `.opencode/commands/*.md`, `docs/architecture.md` · Src: project: docs/architecture.md §10
- **[AGENT-QUALITY-GATE-RULE-IDENTICAL] Quality-gate rule is identical everywhere** — The mandatory gate order and the per-task focused-checks rule read the same in the root agent guide, the vendor instruction surfaces and the orchestrator, gatekeeper and implementer agents, with no copy adding, dropping or reordering a gate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.github/copilot-instructions.md`, `.opencode/agents/gatekeeper.md`, `.opencode/agents/orchestrator.md` · Src: [1], project: AGENTS.md
- **[AGENT-RULES-NEVER-CONTRADICT-DOCS] Agent rules never contradict docs** — Where the root agent guide, an agent, a command or a locally authored skill states a rule also stated in `docs/**`, the wording matches or defers to the doc; the vendor instruction surfaces point to the root agent guide and `docs/architecture.md` as rule sources and state no rule absent from or different in the root guide; and when the code-review configuration enables knowledge-base code guidelines, every file pattern matches an existing file and the applied instruction files hold no rule conflicting with the root guide.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `AGENTS.md`, `.github/copilot-instructions.md`, `.opencode/commands/*.md`, `docs/unit-testing.md`, `docs/acceptance-testing.md` · Src: [1], [9], [10], project: docs/architecture.md §10

## 7. Platinum aims

- **[AGENT-AGENTS-REFERENCE-SHARED-RULES] Agents reference shared rules instead of restating them** — Every agent prompt and command points to the root agent guide, the single instruction source, for the shared safety, git and MemPalace protocols instead of copying their text, so a rule changes in one place.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `AGENTS.md`, `.opencode/agents/*.md`, `.opencode/commands/*.md` · Src: [1], [7]
- **[AGENT-PERMISSIONS-VALIDATED-AUTOMATICALLY] Permission baseline is validated automatically** — The effective V2 permissions of every agent are checked against a committed expected-permissions fixture by a repository script, so a drift in any agent role fails before merge.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `opencode.json`, `.opencode/agents/*.md` · Src: [5], [4]

## Sources

[1] AGENTS.md — https://agents.md/ — fetched 2026-10-31 (undated; stewarded by the Agentic AI Foundation, Linux Foundation)
[2] OpenCode — Agent Skills — https://opencode.ai/docs/skills — fetched 2026-10-31 (page updated 2026-10-30; opencode 1.19 installed)
[3] Agent Skills — Specification — https://agentskills.io/specification — fetched 2026-10-31 (undated)
[4] OpenCode — Agents — https://opencode.ai/docs/agents — fetched 2026-10-31 (page updated 2026-10-30; opencode 1.19 installed)
[5] OpenCode — Permissions — https://opencode.ai/docs/permissions — fetched 2026-10-31 (page updated 2026-10-30; opencode 1.19 installed)
[6] OpenCode — Commands — https://opencode.ai/docs/commands — fetched 2026-10-31 (page updated 2026-10-30)
[7] OpenCode — Rules — https://opencode.ai/docs/rules — fetched 2026-10-31 (page updated 2026-10-30)
[8] OpenCode — Config (default_agent) — https://opencode.ai/docs/config — fetched 2026-10-31 (opencode 1.19 installed)
[9] GitHub Docs — Adding repository custom instructions for GitHub Copilot — https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions — fetched 2026-10-31 (undated)
[10] CodeRabbit — Code Guidelines — https://docs.coderabbit.ai/knowledge-base/code-guidelines — fetched 2026-10-31 (undated)
