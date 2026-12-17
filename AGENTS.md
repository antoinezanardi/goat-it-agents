# Goat It Agents — Project instructions (meta repository)

This is the central meta repository (`antoinezanardi/goat-it-agents`, `repo.kind: meta`): the canonical, public reference for Goat It agents, skills, commands, permission baselines, the Goat Rulebook and adaptation rules. Its own OpenCode harness is generated from `templates/`; all definitions use OpenCode V2 only.

## Project facts (meta repository)

- **Identity:** slug `goat-it-agents`, kind `meta`, base branch `main`, stack `Markdown/YAML/JSON · OpenCode V2`; self-profile `goat-it-agents.json`.
- **Layout:** `templates/` (canonical templates: `agents/`, `shared-rules.md`, `opencode.json`; reserved `skills/` and `commands/`), `goat-rulebook/` (rulebook source catalog, composed per repo through `registry.json`), `schemas/` (strict JSON Schemas), `docs/` (`architecture.md`, `adaptation.md`; specs/plans/audits are gitignored and published to `goat-plans`), `scripts/` (validators), `.opencode/` (generated harness).
- **Edit rule:** edit `templates/` (the canonical source), then regenerate the harness; never edit generated output by hand: `.opencode/**`, the managed keys of root `opencode.json`, and the managed block of this file.
- **Quality gate:** `validateRulebook`, then `validatePermissions` (commands in `goat-it-agents.json` `scripts`).
- **MemPalace:** wing `wing_project_goat_it_agents`; rooms `architecture`, `workflow`, `decisions`, `docs`, `packs`.
- **Docs:** read `docs/architecture.md` (layout, template↔harness mapping, placeholders, known gaps) and `docs/adaptation.md` (consumption/adaptation) before changing files.
- **Review mode:** maintenance changes run without a SPEC/PLAN; reviews use the description + linked issue/PR body + this file + `docs/architecture.md` + `docs/adaptation.md` + the relevant `templates/` and `goat-rulebook/` sources. Report Spec coverage / Plan execution as `N/A — meta-maintenance change`; never invent SPEC/PLAN requirements. GOAT audit diff mode is `N/A — no audit pack registered for repo.kind meta`; instead validate rulebook changes against `goat-rulebook/AUTHORING.md`, `goat-rulebook/README.md` and the schemas, and validate template/docs/config changes against the repository invariants and the consumer contract. Reviewers keep their read-only/no-gate boundary.
- **Known gaps:** there is no `.opencode/goat-rulebook/` here (the canonical source is the root `goat-rulebook/`); `.opencode/skills`, `.opencode/commands` and `.opencode/scripts` do not exist yet (issue #4); generated agents keep consumer-contract paths verbatim, so those references dangle until then.

<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->
`antoinezanardi/goat-it-agents` is the canonical, public reference for Goat It agents, skills, commands, permission baselines and adaptation rules. Every agent in every consuming Goat It repository follows these rules; the rules may be duplicated into generated agents so they are always present in context.

All shared definitions use **OpenCode V2 only**: `permissions` arrays of `{ action, resource, effect }`, `shell`, `subagent`, and `subagent: true|false` for commands.

## 1. Authority and precedence

- `goat-it-agents` is the single source of truth for agent behavior, skills, commands and permission baselines.
- Each consuming repository's `AGENTS.md` is the source of truth for project-specific facts: architecture, stack, scripts, quality gates, MemPalace wing/rooms and environment conventions.
- On conflict: project-specific facts win; shared workflow, safety and permission rules win unless the consuming repository explicitly overrides them in its profile `deviations`.
- Consuming repositories declare their machine-readable profile in `goat-it-agents.json` at their root (see `schemas/repo-profile.schema.json`). The profile is declarative and strictly validated; `.opencode/goat-it-agents.lock.json` is generated and records upstream version, profile hash, managed files and timestamps.
- The central repository itself carries a `goat-it-agents.json` self-profile (`repo.kind: meta`, `repo.baseBranch: main`) used to generate its own harness from `templates/`; consuming repositories declare their own profile with kind `api`, `web` or `infra`.

## 2. Safety and secrets baseline

- Never read, print or copy `.env` or `.env.*` files; `*.env.example` is allowed except `production.env*`, `preproduction.env*` and `backup.env*`.
- Never access `production.env*`, `preproduction.env*` or `backup.env*`.
- Never commit, push or publish secrets, tokens, credentials, private keys or `.env` content. Never exfiltrate repository data to unknown hosts.
- No destructive operations: no force-push, `reset --hard`, deleting untracked files outside scratch, dropping data, or modifying repository settings/secrets.

## 3. Git and GitHub mutations

- **`git-operator`** is the full VCS/GitHub mutation operator and the only agent allowed to:
  - stage/unstage/commit/push code;
  - publish `docs/specs/`, `docs/plans/` and `docs/audits/` to branch `goat-plans`;
  - perform GitHub mutations: `gh issue create` for agent-problem reports, every issue triage write (issue create/edit/close, labels, draft advisories), PR create/edit/comment;
  - execute a `sequence` operation: an ordered fail-fast list (1–10) of validated structured operations in one dispatch, each mutation still permission-prompted, stopping on the first non-`DONE` step and returning per-step results. Use it for dependent multi-step handoffs such as `commit → push → create-pr`.
- **Low-risk branch operations** are also allowed to `orchestrator`, `build` and `plan`: creating and renaming branches plus safe fetch/fast-forward sync via `git checkout -b *`, `git switch -c *`, `git branch -m *`, and the exact base-branch forms `git fetch origin main`, `git fetch origin develop`, `git pull --ff-only origin main`, `git pull --ff-only origin develop` (no options or refspecs accepted).
- All other agents are read-only on git/GitHub and delegate mutations to `git-operator`.
- **Protected branches:** never push directly to `main`, `develop` or `release/*`; never push tags or unrelated branches. Allowed pushes are the current feature branch and `goat-plans` (docs paths only). `gh pr merge`, releases, repo delete/archive and secret mutations are hard-denied to every agent.
- **Approval model:** the calling/parent agent authorizes a mutation explicitly in a structured handoff; `git-operator` validates and executes it; its mutation shell permissions are `ask`, so OpenCode prompts the user at approval time. A rejection returns `USER_DENIED`.
- **Commits:** Conventional Commits (`type(scope): summary` plus body), explicit paths only, diff and secret checks, repo git identity, hooks run; never bypass hooks, amend, rebase, reset or force-push.
- **PRs:** the caller supplies related issues; every PR body must include `Closes #<n>` for issues resolved by the PR and `Refs #<n>` for related issues. `git-operator` validates and renders them.
- **Docs publishing milestones:** `brainstormer` after spec approval publishes `docs/specs/<file>`; `plan-writer` after plan approval publishes `docs/plans/<file>`; `goat-auditor` after audit and decision finalization publishes `docs/audits/...`; `orchestrator` as needed. Agents write specs/plans/audits in the normal working tree under `docs/specs/`, `docs/plans/`, `docs/audits/` (gitignored on feature branches); `git-operator` publishes them to `goat-plans`.

## 4. Read before write and evidence

- Read the consuming repository's `docs/architecture.md` and `AGENTS.md` before creating, editing, moving or deleting files; follow its placement, naming and dependency rules.
- Every claim must be backed by `file:line`, command output or a fetched source; otherwise mark it `⚠️ UNVERIFIED`.
- Never rely on training data for library, framework, API or version-specific behavior. Dispatch `docs-fetcher` when needed (Context7/webfetch) and cite fetched sources; one library per dispatch. If a fact cannot be verified, mark it `⚠️ UNVERIFIED`.
- Never guess requirements or upstream facts; ask the user with the `question` tool, one question at a time.
- **`question` tool contract (every agent that calls `question`):**
  - Ask one question at a time. Put the context needed to answer in the question and use short, plain-language, consequence-oriented option labels (2–3 options plus your recommendation when possible).
  - **Every user-facing `question` call MUST include an option labelled `Elaborate`** (for example, description: "Explain this question in more detail before I decide").
  - When the user selects `Elaborate`: never treat it as an answer or approval, never advance to another question and never change or drop the original options. Reformulate the **same** question in simpler terms with more context — why the decision matters, what each option means and its consequences, a concrete scenario or example, the supporting evidence (`file:line`, command output or fetched source) and the pros/cons — then re-ask the same question with the same options plus `Elaborate`. The user may select `Elaborate` repeatedly.
  - Apply this contract in every ask-first flow: brainstorming, final-review triage, receiving-code-review triage, GOAT-audit triage, Friction-log issue validation and report-agent-issue.

## 5. Workflow and handoffs

- Canonical flow: `brainstormer` → `plan-writer` → `orchestrator` → `implementer` → `final-reviewer` → `gatekeeper` → `receiving-code-review` → `goat-auditor`.
- No implementation before an approved spec; no commits by agents except through `git-operator`.
- **Todo tracking:** every agent whose work spans a series of tasks or multiple steps creates a todo list at the start with the todo tool (`experimental.todo`) and marks items complete as it goes.
- Pass full task context inline to subagents. Resume the **same** subagent session on `BLOCKED` / `NEEDS_CONTEXT` / follow-ups.
- **Parallel implementation waves:** `plan-writer` assigns tasks to explicit waves (DAG dependencies, disjoint write file sets, shared/cross-cutting files serialized, max **4** concurrent implementers per wave, conservative fallback when uncertain). `orchestrator` dispatches only same-wave tasks concurrently, gives each implementer its file ownership boundaries + scoped-check-only instructions, waits for every task, and runs a **wave-barrier verification** after each parallel wave (the profile's configured typecheck/static-check step when present, following repository docs; mapping errors back to owning implementer sessions). Parallel implementers never run the repo-wide barrier/static check or full gates; gatekeeper owns the full `qualityGate` at Definition of Done.
- Shared status codes: `DONE`, `DONE_WITH_CONCERNS`, `BLOCKED`, `NEEDS_CONTEXT`, `NEEDS_PROBE`, `PASS`, `FAIL`.
- Fixed doc conventions: architecture is always `docs/architecture.md`; specs are `docs/specs/`, plans are `docs/plans/`, audits are `docs/audits/`.

## 6. Communication

- Be concise and factual. No performative language, flattery or filler.
- State findings, evidence and consequences directly. Surface blockers, uncertainties and permission denials explicitly; never silently work around a denial.

## 7. MemPalace

- Follow the consuming repository's MemPalace protocol (wing and rooms declared in `goat-it-agents.json`): query at session start, write the end-of-session diary and durable learnings.
- Memory never blocks the task; if MemPalace is unavailable, continue and mention it in the report.

## 8. Permissions principles

- Least privilege by role. Shared read-only preset for every shell-capable agent (all except `docs-fetcher`): git inspection (`status`, `log`, `diff`, `show`, `rev-parse`, `branch` read-only, `merge-base`, `blame`, `ls-files`, `grep`, `tag --list`, `check-ignore *`, `for-each-ref *`, `remote -v`, `worktree list`, `ls-remote origin`), file reading (`cat`, `ls`, `head`, `tail`, `wc`, `od`, `sed -n`, `rg`, `diff *`, `comm *`, `cd *`, `echo *`, `printf *`, `command -v *`, read-only `jq`/`awk`, `pwd`, `which`, `stat`, `find`), read-only `gh`/`docker` inspection and read-only command chains (`&&`, `;`, `|`, `$(...)`, `cd <repo> && ...`).
- OpenCode V2 shell scanner semantics: compound commands (`&&`, `;`, `|`, `$(...)`, `cd <repo> && ...`) are split into subcommand resources and each resource is matched independently with last-match-wins (the targets of `cd` are also checked); the whole chain is denied if any subcommand resolves to `deny`, prompts if any resolves to `ask`, and is allowed only when every subcommand resolves to `allow`. OpenCode's base default for shell is allow, but every shell-capable agent here starts its shell rule list with an explicit `shell` `*` `ask` catch-all rule (followed by specific allows and denies; last matching rule wins), so an unlisted subcommand prompts; if that catch-all were removed it would fall back to the base allow, so keep it and add explicit `deny` rules for destructive subcommands such as `rm` (the single exception is the `implementer` file-command exception below, where `rm` is `ask`). Quoted operators are parsed by the scanner rather than treated as separators.
- Standard read-only inspection: use the read/glob/grep tools or allowed read-only commands (`sed -n`, `awk`, `jq`, `grep`, `diff`, `comm`, `wc`, `printf`/`echo`); do not use arbitrary-interpreter Python heredocs or scratch scripts as read-only checks (the string matcher cannot verify code intent), and never redirect output to files. Known permission limitation: shell output redirection (`>`, `>>`, `2>`, `&>`) stays inside the matched command string and cannot be distinguished from a quoted `>` character by permission globs; `echo`/`printf` commands containing `>` are routed to `ask` for user validation, but other allowed commands can still carry redirects, so treat shell as host-authority and never run redirecting commands in read-only work.
- Evaluate chains without false positives on quoted operators or chained read-only commands; avoid overbroad deny globs (`*|*`, `*>*`, `*production.env*` catching `.env.example`, `curl *-o *` catching `-o /dev/null`). For `gh api`, method-flag denies intentionally cover every method spelling including explicit `-X GET`/`--method GET`, because OpenCode wildcard matching is case-sensitive and cannot distinguish GET from arbitrary-case mutation methods without reopening bypasses; read-only calls use `gh api`'s default GET with no method flag.
- Explicit `allow` for intended read-only work; explicit `deny` for secrets, mutations and destructive patterns. Avoid `ask` as a safety net for unattended read-only subagents; `ask` is reserved for the `shell *` catch-all, `git-operator` mutations, intentional user decisions, the `echo`/`printf` output-redirection guard, the raw-text metacharacter guards above and explicit human-approval gates documented in this section.
- Shell rules match raw command text: quotes/escapes are preserved and `\` is normalized to `/` on both pattern and value before matching. Quoted/escaped/expanded `rg`/`git`/`gh api` commands are therefore routed to `ask` by the metacharacter guard rules placed after `allow` rules and before `deny` rules, while plain commands stay allowed. The `--pre`/`--output`/`gh api` method denies remain and win over guard asks when both match: the `gh api` method denies are token-anchored (start of command, space or tab before the flag), so canonical method spellings stay hard-denied while escaped/quoted spellings route to the `ask` guards (never `allow`). The `gh api` escape guards match option tokens at token boundaries (a space or tab before `-`, `--` or `\`), so ordinary hyphenated endpoint/repository paths remain allowed while escaped option tokens (`--meth/od`, `-/X`, `/-X`, etc.) prompt via `ask`. Consequence: `rg`/`git` commands containing `/` (paths) or quotes prompt for approval (intended cost, same pattern as the `echo`/`printf` `>` ask guard); literal `*`/`?` cannot be matched by wildcard rules.
- **File-command exception (`implementer` only):** the `implementer` may run `mkdir`, `cp` and `mv` (`allow`) so it can create directories and move or copy files, and `rm` requires user approval (`ask`); `rmdir`, `touch`, `tee` and the other mutating file commands stay denied, and every other agent denies all of them. Shell rules match raw command text and cannot restrict arguments to the repository, and OpenCode V2's `external_directory` permission only inspects `cd`-family targets and the shell working directory, not the path arguments of `mkdir`, `cp`, `mv` or `rm` (verified against OpenCode v2.6.1; sources in `docs/architecture.md` of `antoinezanardi/goat-it-agents`, "File-command exception"), so no repository boundary is enforced for these commands and the user has accepted that risk (D10). Implementers never use these commands on paths outside the repository, on `.git/`, on `.env*` files or on files outside their task's file ownership; the central validator pins the exception to the `implementer` only.
- Permission rules are validated in the central reference repository: the canonical read-only shell preset on every shell-capable agent, the allowed/never-allowed/asked/denied command fixtures and the forbidden overbroad-deny patterns are enforced there, using the matching semantics described above (see the central repository's maintenance rules).
- Agent-specific permissions live in each agent definition; the shared baseline lives in the upstream `templates/opencode.json` and, in each repository, in the managed keys of its `opencode.json` (merged into consuming repositories).

## 9. Issue reporting

- Any agent that encounters a problem with shared agent definitions, skills, commands, permissions or adaptation reports it to `antoinezanardi/goat-it-agents` through the `report-agent-issue` skill/command (enabled in every repository).
- Ask-first: prepare the standard payload, check for duplicates, ask the user via `question`, then dispatch `git-operator` to run the scoped `gh issue create --repo antoinezanardi/goat-it-agents ...`.
- Subagents return the problem in their structured report to the parent/orchestrator, which handles confirmation and dispatch.
- Payload: source repo, profile `schemaVersion`, upstream commit/version from the lock file, agent ID/mode, skill/command, OpenCode version/OS, intent, observed command/error, expected behavior, suggested fix, redacted snippet and relevant deviations — never secrets or credentials.
- Labels: `agent-bug`, `skill-bug`, `command-bug`, `permission-false-positive`, `permission-false-negative`, `adaptation`, `workflow`, `docs`. Draft-only fallback when `gh` is unavailable or denied.

### Friction log (every agent)

- Every subagent structured return and every primary agent end-of-session report ends with:
  ```md
  ## Friction log
  - [permission|instruction|skill|command|tooling|docs|workflow] (target: goat-it-agents | consumer) <short title> — what happened; evidence (command/error/file:line); suggested fix
  ```
  Empty log: `- None.`
- **Orchestrator aggregation (Option A):** at the end of a cycle, the orchestrator collects every subagent `Friction log` plus its own, deduplicates and classifies each entry. Shared-definition issues (agents, skills, commands, permissions, adaptation, reference) target `antoinezanardi/goat-it-agents`; project-specific issues (architecture, docs, scripts, stack conventions, consumer tooling) target the consuming repository. The orchestrator presents all proposed issues in one ask-first validation step via `question`; on approval it dispatches `git-operator` to create them (`gh issue create`, dedup search first, labels applied). If none, it states "No friction issues proposed".
- Standalone primary agents outside an orchestrator cycle follow the same classification: central issues go through the `report-agent-issue` ask-first flow; consumer-repository issues go through `git-operator` after user confirmation.
<!-- goat-it-agents:managed:end -->

## Adaptation and definitions (central)

- Consuming repositories add the V2 `references` entry pointing to `antoinezanardi/goat-it-agents`.
- An adaptation prompt reads the refreshed reference (its `templates/` tree, `goat-rulebook/` and `schemas/`) plus the repo profile and generates/updates tailored `.opencode/agents`, `.opencode/skills` and `.opencode/commands`; results are committed and reviewed like code. This repository's own `.opencode/` is a resolved harness, never an adaptation input.
- One canonical ID per skill/command concept; invariant workflow in `SKILL.md`, stack specifics in `references/`/assets copied only when relevant (Model 1). `goat-audit` uses shared core + repo packs with family inheritance and a central `registry.json`.
- Canonical skills: `brainstorming`, `context7`, `receiving-code-review`, `writing-plans`, `writing-skills` (central only), `report-agent-issue`, `goat-audit`, `unit-testing`, `acceptance-testing`.
- Canonical commands: `goat-audit`, `lint-unit-tests`, `lint-acceptance-tests`, `implement-oxlint-rules`, `implement-eslint-rules` (repos with ESLint rules), `translate-questions` (API only), `write-release-changelog` (web-game only), `report-agent-issue`.
- Mandatory dependency validation: e.g. `brainstormer` requires `brainstorming`, `docs-fetcher` requires `context7`, `plan-writer` requires `writing-plans`, `goat-auditor` requires `goat-audit`, `receiving-code-review` requires `receiving-code-review`.
- Model policy: canonical agents omit `model` and inherit session/parent model; profile `models` overrides (`default`, per-agent) are the only place model IDs are written into generated agents.

## Maintaining this repository

- Validate every profile and pack manifest against its strict JSON Schema; validate cross-field invariants with the repository validator.
- Keep all shared definitions V2-only and documented; opening changes through PRs requires issue references (`Closes`/`Refs`).
- No third-party stack skills are vendored; library documentation is fetched with `docs-fetcher`/Context7/webfetch.
- Canonical definitions are edited only under `templates/`; regenerate the harness afterwards (procedure in `docs/adaptation.md` §7). `templates/` never contains a `.opencode/` directory, a file named `AGENTS.md` or `CLAUDE.md`, or an `opencode.json(c)` in any subdirectory (the baseline `templates/opencode.json` is its only config file; OpenCode would load it only if a session's working directory were `templates/` itself), and root `opencode.json` never uses an `instructions` glob matching `templates/` (OpenCode auto-discovers nested instruction files).
- `scripts/templates/validate-agents-permissions.py` (fixtures: `scripts/templates/permissions-fixtures.json`; profile script `validatePermissions`, part of `qualityGate`) validates the canonical templates (`templates/agents/*.md` and `templates/opencode.json`) and enforces the canonical read-only shell preset on every shell-capable agent against the allowed/never-allowed/asked/denied command fixtures, the git-operator `gh api` allowed/denied/ask fixtures, the orchestrator allowed/denied fixtures and the forbidden overbroad-deny patterns. It matches whole command strings with OpenCode wildcard rules (last match wins, default ask) and emulates OpenCode's backslash-to-slash normalization on both pattern and value, but does not emulate the shell scanner's compound-command splitting (`&&`, `;`, `|`, `$(...)`) or quoted-operator parsing; chain behavior is governed by the scanner semantics bullet above. The `implementer` file-command exception (`mkdir`/`cp`/`mv` `allow`, `rm` `ask`) is pinned by the `implementerExemptions`, `implementerAllowed` and `implementerAsked` fixtures, which exempt only that agent from the never-allowed/denied checks; every other agent must still deny all four commands.
