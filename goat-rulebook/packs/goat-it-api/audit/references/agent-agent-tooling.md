# AGENT — AI-agent tooling hygiene

Hygiene of the AI-agent tooling that builds and reviews the Goat It API: the root agent guide contract, the OpenCode V2 agents, skills and commands under `.opencode/agents/**`, `.opencode/skills/**` and `.opencode/commands/**`, the repository OpenCode configuration and V2 permission model, the managed read-only Goat Rulebook under `.opencode/goat-rulebook/**`, the repository-owned `goat-rulebook/` overlay and its `overlay.json`, the provenance lock file `.opencode/goat-it-agents.lock.json`, the vendor instruction surfaces, and the GOAT audit references themselves. Documentation paths follow the fixed conventions (`docs/architecture.md`, `docs/specs/`, `docs/plans/`, `docs/audits/`). The bar: every instruction an agent reads is true for this repository today, every cross-reference resolves, V2 permissions enforce each agent's role, the managed rulebook cannot be edited in place, repository-specific rulebook changes go through the committed overlay, and no agent rule contradicts the maintained documentation.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** human documentation drift (README, CONTRIBUTING, guide content) → DOCS · CI workflows, required checks and repository settings → CICD · OpenCode plugin and skill package supply chain → SUP · application file placement → ARCH · lint and TypeScript rules → CODE · test strategy and test-file conventions → TEST · secrets in code or config → SEC

## Contents

- [1. AGENTS.md integrity](#1-agentsmd-integrity)
- [2. Skills hygiene](#2-skills-hygiene)
- [3. Agent definitions](#3-agent-definitions)
- [4. Commands](#4-commands)
- [5. OpenCode configuration](#5-opencode-configuration)
- [6. Copilot and other agent surfaces](#6-copilot-and-other-agent-surfaces)
- [7. GOAT Rulebook self-integrity](#7-goat-rulebook-self-integrity)
- [Sources](#sources)

## 1. AGENTS.md integrity

- **[AGENT-01] The root agent guide carries the canonical sections** — One root agent guide covers the canonical sections defined by the AGENTS.md standard — project overview and stack, build/run/lint/test commands, code and test style, git and pull-request expectations and useful paths — and no competing root instruction file exists.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `AGENTS.md`, `README.md` · Src: [1], [7]
- **[AGENT-02] Architecture is mandatory reading before any file change** — The root agent guide states that the architecture guide is the single source of truth, must be read in full before planning or creating, editing, moving or deleting a repository file, and names the obligation for planners, implementers and reviewers.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `AGENTS.md`, `docs/architecture.md` · Src: [1], project: docs/architecture.md §1
- **[AGENT-03] The Definition of Done is current and conditional** — The Definition of Done lists every conditional item enforced by the repository, and each item states its trigger so an agent can decide applicability without guessing.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `AGENTS.md` · Src: [1], project: AGENTS.md
- **[AGENT-04] The skill list matches installed skills** — The root agent guide's skill list names exactly the installed skills under the managed skills directory, with matching names and no missing or unlisted skill.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.opencode/skills/**` · Src: [1], [2]
- **[AGENT-05] Command and agent lists match installed files** — The root agent guide lists every installed command with a one-line purpose and names every installed agent where the workflow refers to it; no listed entry is absent and no installed definition is unlisted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.opencode/commands/*.md`, `.opencode/agents/*.md` · Src: [1], [4], [6]
- **[AGENT-06] No competing root instruction file exists** — The repository has exactly one root agent instruction file; vendor-specific instruction files defer to it instead of restating a different rule set, and no secondary root file overrides it.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `AGENTS.md`, `.github/copilot-instructions.md`, `.coderabbit.yaml` · Src: [1], [7], [9]

## 2. Skills hygiene

- **[AGENT-07] Skill frontmatter is valid and unique** — Every installed skill entry point has YAML frontmatter whose name equals its folder, follows the documented kebab-case identifier format, is unique across the skills tree and within 64 characters, and whose non-empty description is within 1,024 characters and states what the skill does and when to use it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.opencode/skills/**` · Src: [2], [3], project: docs/architecture.md
- **[AGENT-08] Adaptation lockfile entries resolve** — Every managed file recorded in the adaptation lockfile exists and matches its recorded content hash.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/goat-it-agents.lock.json`, `.opencode/skills/**` · Src: [2], project: .opencode/goat-it-agents.lock.json
- **[AGENT-09] Each skill has one directory and entry point** — Every skill directory has one entry-point document at its root, supporting files stay inside that skill directory, and no nested directory outside the installed skill layout is treated as a skill.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/skills/**` · Src: [2], [3]
- **[AGENT-10] No stale or unreferenced skill remains** — Every directory under the skills tree is a declared managed skill or a documented local skill; retired or removed skills are absent from disk, and no empty or placeholder skill directory remains.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.opencode/skills/**`, `.opencode/goat-it-agents.lock.json`, `AGENTS.md` · Src: [2], project: AGENTS.md
- **[AGENT-11] Skill descriptions state their trigger** — Every installed skill description opens with the documented third-person trigger, names both the capability and the situations that activate it, and is neither an imperative command nor a restatement of its folder name.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.opencode/skills/**` · Src: [3], [2], project: docs/architecture.md
- **[AGENT-12] Skill-internal references resolve** — Every relative path, template, script and section reference inside an installed skill resolves within its skill directory, the repository or the managed rulebook; no skill points at a missing or machine-local target.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/skills/**` · Src: [2], [3]

## 3. Agent definitions

- **[AGENT-13] Agent definitions are valid for OpenCode** — Every agent definition has a description, a valid mode, a resolvable model source and a step budget; the configured default agent exists as a primary agent; and each agent mode matches the role its prompt claims.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/agents/*.md`, `opencode.json` · Src: [4], [8]
- **[AGENT-14] Retired V1 agent keys are absent** — Every agent definition omits retired V1 configuration keys and uses the V2 permission array, shell and subagent controls exclusively.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/agents/*.md` · Src: [4], [5]
- **[AGENT-15] Agent permissions are least-privilege** — Each agent's effective V2 permissions follow least privilege from the shared read-only baseline: every capability its prompt requires is explicitly allowed or prompted, and broad allows are paired with denials of their mutating or destructive forms.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.opencode/agents/*.md`, `opencode.json` · Src: [5], [4]
- **[AGENT-16] Edit scope matches the agent role** — Every agent's edit scope matches its role: review and documentation-fetch agents deny edits, design and planning agents edit only their documented output directories, implementation agents edit within project scope, and no read-only agent can write files through an allowed shell action.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/agents/*.md`, `opencode.json` · Src: [4], [5], project: docs/architecture.md §10
- **[AGENT-17] VCS mutations are reserved to the mutation operator** — Only the dedicated VCS/GitHub mutation operator is instructed to stage, commit, push or perform GitHub writes; every other agent prompt and command delegates such mutations to it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.opencode/agents/*.md`, `.opencode/commands/*.md` · Src: [1], [5], project: AGENTS.md
- **[AGENT-18] Agent rules never contradict maintained docs** — Every rule an agent prompt, command or installed skill restates from a maintained project guide matches that guide or explicitly defers to it; no agent invents a placement, gate or test rule the documentation does not state.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.opencode/agents/*.md`, `.opencode/commands/*.md`, `docs/architecture.md`, `docs/unit-tests.md` · Src: [1], [7], project: docs/architecture.md §1

## 4. Commands

- **[AGENT-19] Every command binds to an existing agent** — Every command binds to an existing agent or OpenCode built-in and its instructions fit that agent's V2 permissions, so a read-only command never asks its agent to write files.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/commands/*.md`, `.opencode/agents/*.md` · Src: [6], [4]
- **[AGENT-20] Command arguments and usage are documented** — Every command that takes arguments documents their names, order and meaning, and the root agent guide gives each command a one-line purpose matching its behaviour.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.opencode/commands/*.md`, `AGENTS.md` · Src: [6], [1]
- **[AGENT-21] No dead command remains** — Every installed command is reachable from the documented workflow and its referenced scripts and checklists exist; a removed workflow step leaves no orphan command file.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/commands/*.md`, `package.json`, `AGENTS.md` · Src: [6], project: AGENTS.md
- **[AGENT-22] Command definitions are self-describing** — Every command definition states when to invoke it and what it produces, follows repository language and naming, and defers maintained guides it does not own.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.opencode/commands/*.md` · Src: [6], [1]

## 5. OpenCode configuration

- **[AGENT-23] Model and default-agent configuration resolves** — The OpenCode configuration parses against its schema, its main and small model references resolve to available models, the configured default agent names an existing primary agent, and every per-agent model override resolves to an available model.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `opencode.json`, `.opencode/agents/*.md` · Src: [8], [4]
- **[AGENT-24] Plugins and providers are intentional and secret-free** — Every configured plugin is a real package the project intends to load, and the configuration contains no credential, secret, private URL or machine-specific path unresolvable from a fresh clone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `opencode.json`, `package.json` · Src: [8], [7]
- **[AGENT-25] Language servers and formatting aids are intentional** — Every configured language-server entry names an installed command and supported language, and the configuration defines how lint and type feedback reaches agents or states that no server is configured.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `opencode.json`, `package.json` · Src: [8], [7]
- **[AGENT-26] Global shell catch-all prevents permissive fallback** — The global shell permission starts from an ask-or-deny catch-all, mutation denials match both bare and argument command forms, and no later agent rule re-allows a denied command outside documented path-scoped exceptions.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `opencode.json`, `.opencode/agents/*.md` · Src: [5], [8], project: docs/architecture.md
- **[AGENT-27] Runtime limits are deliberate and bounded** — Compaction, subagent depth and per-agent step budgets are set to bounded values the documented workflow sustains, with every loop bounded by a step count and the primary agent budget sized for its delegated workflow.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `opencode.json`, `.opencode/agents/*.md` · Src: [8], [4], project: docs/architecture.md

## 6. Copilot and other agent surfaces

- **[AGENT-28] Copilot instructions point to canonical rules** — The Copilot instruction file names the root agent guide and architecture guide as its rule sources, requires reading them before acting, and states no rule absent from or different in those sources.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/copilot-instructions.md`, `AGENTS.md`, `docs/architecture.md` · Src: [9], [1]
- **[AGENT-29] Code-review knowledge-base patterns resolve** — When code-review guidelines are enabled, every configured file pattern matches an existing file, referenced instruction files conflict with no canonical rule, and merge-gating review settings match the repository's documented process.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.coderabbit.yaml`, `AGENTS.md`, `.github/CONTRIBUTING.md` · Src: [10], [1], project: docs/architecture.md
- **[AGENT-30] Agent surfaces do not duplicate contradicting rules** — Rules restated across the root agent guide, vendor instruction surfaces and installed skills use the same documented values for gate order, coverage threshold, branch target and package manager; a surface that cannot stay in sync links the canonical rule instead of copying it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.github/copilot-instructions.md`, `.coderabbit.yaml`, `.opencode/skills/**` · Src: [1], [9], [10], project: docs/architecture.md

## 7. GOAT Rulebook self-integrity

- **[AGENT-31] Category index matches reference files** — The Goat Rulebook category index lists every reference file, its code, mapped decision docs, diff triggers and its Checks, Core and Reach totals, and each count equals the checks, Core marks and reach marks present in that reference file.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.opencode/goat-rulebook/**` · Src: project: .opencode/goat-rulebook/audit/index.md §4.4, project: .opencode/goat-rulebook/audit/index.md §4.5, project: .opencode/goat-rulebook/audit/index.md §6
- **[AGENT-32] Reference files keep check format and gap-free IDs** — Every reference check matches the documented line format with gap-free category IDs, diff marks only for static evidence and source numbers resolving in the file's Sources list.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/goat-rulebook/audit/references/**` · Src: project: .opencode/goat-rulebook/audit/index.md §4.1, project: .opencode/goat-rulebook/audit/index.md §4.2
- **[AGENT-33] Every Look glob resolves to a tracked path** — Every Look glob in a rulebook reference matches at least one tracked path; a glob that matches nothing is reported with its check ID instead of remaining a dead hint.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: project: .opencode/goat-rulebook/audit/index.md §11
- **[AGENT-34] Every source URL resolves** — Every URL in a rulebook reference's Sources list returns a final 2xx after redirects; a dead link is reported with its source number rather than silently kept.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: project: .opencode/goat-rulebook/audit/index.md §11
- **[AGENT-35] The rulebook ships its templates and decision protocol** — The resolved Goat Rulebook ships its full-audit report template, triage templates, decision-note protocol and checklist-maintenance rules, and every check ID cited by an agent, command or template resolves to an active check line.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.opencode/goat-rulebook/**`, `.opencode/agents/*.md`, `.opencode/commands/*.md` · Src: project: .opencode/goat-rulebook/audit/index.md §7, project: .opencode/goat-rulebook/audit/index.md §11
- **[AGENT-36] Every agent declares the MemPalace session protocol** — Every agent definition references the MemPalace session protocol owned by the root agent guide instead of restating its tool list, and every agent names the single canonical wing declared by that protocol.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.opencode/agents/*.md` · Src: project: AGENTS.md

## Sources

[1] AGENTS.md: https://agents.md/ (fetched 2026-11-04)
[2] OpenCode — Agent Skills: https://opencode.ai/docs/skills (fetched 2026-11-04)
[3] Agent Skills — Specification: https://agentskills.io/specification (fetched 2026-11-04)
[4] OpenCode — Agents: https://opencode.ai/docs/agents (fetched 2026-11-04)
[5] OpenCode — Permissions: https://opencode.ai/docs/permissions (fetched 2026-11-04)
[6] OpenCode — Commands: https://opencode.ai/docs/commands (fetched 2026-11-04)
[7] OpenCode — Rules: https://opencode.ai/docs/rules (fetched 2026-11-04)
[8] OpenCode — Config: https://opencode.ai/docs/config (fetched 2026-11-04)
[9] GitHub Docs — Adding repository custom instructions for GitHub Copilot: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions (fetched 2026-11-04)
[10] CodeRabbit — Code Guidelines: https://docs.coderabbit.ai/knowledge-base/code-guidelines (fetched 2026-11-04)
