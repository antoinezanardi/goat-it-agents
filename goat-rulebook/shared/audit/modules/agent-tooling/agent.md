# AGENT — agent-tooling module

## Root agent guide

- **[AGENT-ROOT-AGENT-GUIDE-CANONICAL-SECTIONS] The root agent guide carries the canonical sections** — One plain-Markdown root agent guide covers project overview, stack and structure, build and run commands, lint, typecheck and test commands including how to run a single test, code and test style and conventions, commit and pull-request expectations and useful paths.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2]
- **[AGENT-SINGLE-ROOT-INSTRUCTION-FILE] No competing root instruction file exists** — The repository has exactly one root agent instruction file; vendor-specific instruction files defer to it instead of restating a different rule set, and no secondary root file overrides it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [3]
- **[AGENT-ARCHITECTURE-MANDATORY-READ-FIRST] Architecture is mandatory reading before any file change** — The root agent guide states that the architecture guide is the single source of truth, must be read in full before planning or creating, editing, moving or deleting a repository file, and names the obligation for planners, implementers and reviewers.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], project: @decision
- **[AGENT-FILE-CHANGERS-READ-ARCHITECTURE] File-changing agents consult the architecture guide** — Every agent, skill and command that can plan, create, edit or move project files instructs reading the architecture guide before that work, and none restates a placement rule that differs from it.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: project: @decision
- **[AGENT-DEFINITION-DONE-CURRENT-CONDITIONAL] The Definition of Done is current and conditional** — The Definition of Done lists every conditional item enforced by the repository, and each item states its trigger so an agent can decide applicability without guessing.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], project: @decision
- **[AGENT-GUIDE-LISTS-MATCH-INSTALLED] Root guide lists match installed definitions** — The root agent guide lists every installed command with a one-line purpose, names every installed agent, lists exactly the installed skills with matching names in alphabetical order, and names no command, agent or skill absent from the installed set or an OpenCode built-in.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [4], [5], [6]

## Skills

- **[AGENT-SKILL-FRONTMATTER-VALID] Skill frontmatter is valid and unique** — Every installed skill entry point starts with YAML frontmatter whose name equals its folder, follows the documented kebab-case identifier format, is 1–64 characters and unique across the skills tree, and whose non-empty description of 1–1,024 characters states what the skill does and when to use it (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], [7], project: @decision
- **[AGENT-SKILL-DESCRIPTIONS-STATE-TRIGGER] Skill descriptions state their trigger** — Every installed skill description opens with a third-person `Use when …` trigger naming the situations that activate it, and is never an imperative command, an internal label or a restatement of its folder name (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], [4], project: @decision
- **[AGENT-SKILL-SINGLE-DIRECTORY-ENTRYPOINT] Each skill has one directory and entry point** — Every skill directory has one entry-point document at its root, supporting files stay inside that skill directory, and no nested directory outside the installed skill layout is treated as a skill.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [7]
- **[AGENT-DECLARED-MANAGED-LOCAL-SKILLS] No stale or unreferenced skill remains** — Every directory under the skills tree is a declared managed skill or a documented local skill; no stale, unreferenced, empty or placeholder skill directory remains.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], project: @decision
- **[AGENT-SKILL-INTERNAL-REFERENCES-RESOLVE] Skill-internal references resolve** — Every relative path, template, script and section reference inside an installed skill resolves within its skill directory, the repository or the managed rulebook; no skill points at a missing or machine-local target.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [7]

## Agent definitions

- **[AGENT-DEFINITIONS-VALID-OPENCODE] Agent definitions are valid for OpenCode** — Every agent definition has a description, a mode of `primary`, `subagent` or `all` matching the role its prompt claims, a resolvable model source and a step budget set with `steps` rather than the deprecated `maxSteps`, sets `hidden` only on subagents, and the configured default agent exists as a primary agent (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [8]
- **[AGENT-V2-AGENT-CONFIGURATION-EXCLUSIVE] Agent definitions use V2 configuration only** — Every agent definition grants tool permissions, including `question`, `todowrite`, `webfetch`, `websearch` and `doom_loop`, only through the V2 `permissions` array of `{action, resource, effect}` with `shell` and `subagent` controls, never through the deprecated `tools` field or a per-tool pattern object (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [9]
- **[AGENT-RULES-MATCH-MAINTAINED-DOCS] Agent rules never contradict maintained docs** — Every rule the root agent guide, an agent prompt, a command or an installed skill restates from a maintained project document, anywhere in the documentation tree, matches that document or explicitly defers to it; no agent invents a placement, gate or test rule the documentation does not state.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [2], [3], project: @decision
- **[AGENT-AGENTS-REFERENCE-SHARED-RULES] Agents reference shared rules instead of restating them** — Every agent prompt and command points to the root agent guide, the single instruction source, for the shared safety, git and memory protocols instead of copying their text, so a rule changes in one place.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], [2]

## Commands

- **[AGENT-COMMAND-BINDS-EXISTING-AGENT] Every command binds to an existing agent** — Every command binds to an existing agent or OpenCode built-in and its instructions fit that agent's V2 permissions, so a read-only command never asks its agent to write files.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [5]
- **[AGENT-COMMAND-ARGUMENTS-USAGE-DOCUMENTED] Command arguments and usage are documented** — Every command that takes arguments documents their names, order and meaning, and the root agent guide gives each command a one-line purpose matching its behaviour.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], [1]
- **[AGENT-INSTALLED-COMMANDS-REACHABLE] No dead command remains** — Every installed command is reachable from the documented workflow and its referenced scripts and checklists exist; a removed workflow step leaves no orphan command file.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision
- **[AGENT-COMMAND-DEFINITIONS-SELF-DESCRIBING] Command definitions are self-describing** — Every command definition states when to invoke it and what it produces, follows repository language and naming, and defers maintained guides it does not own.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], [1]

## OpenCode configuration

- **[AGENT-MODEL-DEFAULT-AGENT-CONFIG-RESOLVES] Model and default-agent configuration resolves** — The OpenCode configuration parses against its schema, its main and small model references resolve to available models, the configured default agent names an existing primary agent, and every per-agent model override resolves to an available model.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], [5]
- **[AGENT-PLUGINS-PROVIDERS-INTENTIONAL-SECRET-FREE] Plugins and providers are intentional and secret-free** — Every configured plugin is a real package the project intends to load, and the configuration contains no credential, secret, private URL or machine-specific path unresolvable from a fresh clone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], [2]
- **[AGENT-LANGUAGE-SERVERS-FORMATTING-INTENTIONAL] Language servers and formatting aids are intentional** — Every configured language-server entry names an installed command and supported language, and the configuration defines how lint and type feedback reaches agents or states that no server is configured.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8], [2]
- **[AGENT-RUNTIME-LIMITS-DELIBERATE-BOUNDED] Runtime limits are deliberate and bounded** — Compaction, subagent depth and per-agent step budgets are set to bounded values the documented workflow sustains, with every loop bounded by a step count and the primary agent budget sized for its delegated workflow.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8], [5], project: @decision

## Permissions

- **[AGENT-PERMISSIONS-LEAST-PRIVILEGE] Agent permissions are least-privilege** — Each agent's effective V2 permissions follow least privilege from the shared read-only baseline: every command, tool or subagent its prompt requires is allowed or prompted, each broad allow (for example `gh`, `curl`, `sed`, `git`, `docker compose`) is followed by denials of its mutating or destructive forms or narrowed to read-only subcommands, every subagent block starts with a wildcard deny and allows only the dispatched subagents, and no agent allows reading environment files other than `*.env.example`, the same paths being denied to broad shell readers (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9], [5]
- **[AGENT-GLOBAL-SHELL-CATCHALL-PREVENTS-PERMISSIVE] Global shell catch-all prevents permissive fallback** — For every agent, the effective shell rules start from an ask-or-deny catch-all so no unmatched command falls back to a permissive default, mutation denials match both bare and argument command forms, and no later agent rule re-allows a denied command outside documented path-scoped exceptions (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9], [8], project: @decision
- **[AGENT-EDIT-SCOPE-MATCHES-ROLE] Edit scope matches the agent role** — Every agent's edit scope matches its role: review and documentation-fetch agents deny edits, design and planning agents restrict edits to a wildcard deny plus their documented output directories, only implementation agents hold project-wide edits, the audit agent edits only the audit output directory, the decision documents of the category index and the root agent guide with its shell block ending in the destructive-form denials, the single advisory publication allow placed after them and the environment-file reader guards last, and no read-only agent can write files through an allowed shell action (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [9], project: @decision
- **[AGENT-VCS-MUTATIONS-RESERVED-OPERATOR] VCS mutations are reserved to the mutation operator** — Only the dedicated VCS/GitHub mutation operator is instructed to stage, commit, push or perform GitHub writes; every other agent prompt and command delegates such mutations to it, with branch creation the sole allowed exception (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [9], project: @decision
- **[AGENT-VCS-MUTATIONS-DENIED-NON-OPERATOR] Commit and push are denied outside the operator** — The V2 shell permissions of every agent other than the mutation operator deny `git add`, `git commit` and `git push` with patterns that match the bare commands as well as the argument forms, and no later agent rule re-allows them (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9], project: @decision
- **[AGENT-PERMISSIONS-VALIDATED-AUTOMATICALLY] Permission baseline is validated automatically** — The effective V2 permissions of every agent are checked against a committed expected-permissions fixture by a repository script, so a drift in any agent role fails before merge.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [9], [5]

## Vendor instruction surfaces

- **[AGENT-VENDOR-INSTRUCTIONS-POINT-CANONICAL] Vendor instruction files point to canonical rules** — Every vendor-specific agent instruction file names the root agent guide and architecture guide as its rule sources, requires reading them before acting, and states no rule absent from or different in those sources.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], [1], project: @decision
- **[AGENT-CODE-REVIEW-KNOWLEDGE-PATTERNS-RESOLVE] Code-review knowledge-base patterns resolve** — When an automated code-review tool has code guidelines enabled, every configured file pattern matches an existing file, referenced instruction files conflict with no canonical rule, and merge-gating review settings match the repository's documented process.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [10], [1], project: @decision
- **[AGENT-SURFACES-SHARED-RULES-CONSISTENT] Agent surfaces do not duplicate contradicting rules** — Rules restated across the root agent guide, vendor instruction surfaces, agent definitions and installed skills use the same documented values for gate order, per-task focused checks, coverage threshold, branch target and package manager, with no copy adding, dropping or reordering a gate; a surface that cannot stay in sync links the canonical rule instead of copying it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [3], [10], project: @decision

## Cross-references and drift

- **[AGENT-CROSS-REFERENCES-RESOLVE] Cross-references resolve** — Every skill, agent, subagent, slash command, section number, step number and GOAT check ID named in the root agent guide, an agent, a command, the OpenCode configuration or an installed skill resolves to an existing file, heading, step or active check line (or an OpenCode built-in); a decision note for a removed check marks the ID as removed and is exempt (verified: opencode 1.19).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [5], [6], [8]
- **[AGENT-RULE-TAG-FAMILIES-MATCH-LINT] Rule-tag families match the lint commands** — The rule-tag families cited by agents equal the families defined in the commands or checklists that own them, plus GOAT check IDs, and no undefined tag is cited.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: project: @decision
- **[AGENT-CITED-PATHS-SCRIPTS-EXIST] Paths and scripts cited in agent files exist** — Every repository path, glob, file suffix and package script cited in the root agent guide, agents, commands and locally authored skills exists verbatim in the repository or package manifest, or is declared future by the category index (diff triggers and decision docs tracked for creation), with no stale script name, moved file or removed directory.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], project: @decision
- **[AGENT-RESTATED-FACTS-MATCH-REPO] Restated repository facts match the repo** — Facts restated in agent prompts, commands and locally authored skills equal the repository configuration and documentation, for example test project names, the locale list, the coverage threshold and test classification types.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision

## Rulebook integrity

- **[AGENT-CATEGORY-INDEX-MATCHES-REFERENCES] Category index matches reference files** — The Goat Rulebook category index lists every reference file, its code, mapped decision docs, diff triggers and its Checks and Core totals, and each count equals the checks and Core marks present in that reference file.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: project: @decision
- **[AGENT-REFERENCE-CHECK-FORMAT-SLUG-ID] Reference files keep check format and unique slug IDs** — Every check in the audit references uses the documented check-line format with its metadata in the documented order, carries a unique semantic slug ID within its category and `Diff: ✓` only with static evidence, every source number resolves in the file's Sources list and every source is cited, and long files have a Contents section.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: project: @decision
- **[AGENT-RULEBOOK-TEMPLATES-DECISION-PROTOCOL] The rulebook ships its templates and decision protocol** — The resolved Goat Rulebook ships its full-audit report template, triage templates, decision-note protocol and checklist-maintenance rules, and every check ID cited by an agent, command or template resolves to an active check line.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: project: @decision
- **[AGENT-LOOK-GLOB-RESOLVES-TRACKED-PATH] Every Look glob resolves to a tracked path** — Every `Look` glob in a rulebook reference matches at least one tracked path, except globs explicitly declared pending consumer migration in the pack audit index; a glob that matches nothing is reported with its check ID.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: project: @decision
- **[AGENT-SOURCE-URL-RESOLVES] Every source URL resolves** — Every URL in a rulebook reference's Sources list returns a final 2xx after redirects; a dead link is reported with its source number rather than silently kept.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: project: @decision

## Sources

[1] AGENTS.md: https://agents.md/ (fetched 2026-11-04)
[2] OpenCode — Rules: https://opencode.ai/docs/rules (fetched 2026-11-04)
[3] GitHub Docs — Adding repository custom instructions for GitHub Copilot: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions (fetched 2026-11-04)
[4] OpenCode — Agent Skills: https://opencode.ai/docs/skills (fetched 2026-11-04)
[5] OpenCode — Agents: https://opencode.ai/docs/agents (fetched 2026-11-04)
[6] OpenCode — Commands: https://opencode.ai/docs/commands (fetched 2026-11-04)
[7] Agent Skills — Specification: https://agentskills.io/specification (fetched 2026-11-04)
[8] OpenCode — Config: https://opencode.ai/docs/config (fetched 2026-11-04)
[9] OpenCode — Permissions: https://opencode.ai/docs/permissions (fetched 2026-11-04)
[10] CodeRabbit — Code Guidelines: https://docs.coderabbit.ai/knowledge-base/code-guidelines (fetched 2026-11-04)
