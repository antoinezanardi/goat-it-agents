# AGENTS

This repository is the canonical, public reference for Goat It agents, skills, commands, permission baselines, the Goat Rulebook and adaptation rules. All definitions use OpenCode V2 only, and this repository's own live harness is generated from `templates/`.

## Architecture — mandatory reading before any file change

[`docs/architecture.md`](docs/architecture.md) is the canonical source for repository layout, the template↔harness mapping, placeholders, rules and the harness-regeneration procedure. Read it before creating, editing, moving or deleting any repository file.

- Plan writers name exact paths and companion files from it.
- Implementers stop and surface a mismatch instead of inventing a rule.
- Reviewers check placement against it.

## Repository structure

- `templates/` — canonical, placeholder-bearing definitions: `agents/`, `shared-rules.md` and managed `opencode.json`; `skills/` and `commands/` are reserved.
- `goat-rulebook/` — Goat Rulebook source catalog composed per repository through `registry.json`.
- `schemas/` — strict JSON Schemas for the repository profile, rulebook registry, pack manifests and overlays.
- `docs/` — [`docs/architecture.md`](docs/architecture.md); `docs/specs/`, `docs/plans/` and `docs/audits/` are gitignored working docs published to `goat-plans`.
- `Makefile` — command entry point (`make help`, `make check`); owns the exact quality-gate commands invoked by profile `scripts`.
- `scripts/` — validation scripts, script tests and fixtures under `scripts/templates/` and `scripts/rulebook/`; `scripts/test_scripts.sh` runs all script tests.
- `.opencode/agents/` — generated harness agents.
- `opencode.json` (root) — generated managed keys.
- `AGENTS.md` (root) — meta sections plus the generated managed shared-rules block.
- `goat-it-agents.json` — self-profile (`repo.kind: meta`).

## General rules

- Edit `templates/` (the canonical source), then regenerate the harness following `docs/architecture.md`; never hand-edit generated output: `.opencode/**`, the managed keys of root `opencode.json` and the managed block of `AGENTS.md`.
- `templates/` never contains a `.opencode/` directory, a file named `AGENTS.md` or `CLAUDE.md`, or an `opencode.json(c)` in any subdirectory (the baseline `templates/opencode.json` is its only config file). Root `opencode.json` never uses an `instructions` glob matching `templates/`.
- Validate repository profiles and pack manifests against their strict JSON Schemas, and cross-field invariants with the repository validator.
- Keep all shared definitions OpenCode V2 only and documented. No third-party stack skills are vendored; library documentation is fetched with `docs-fetcher`/Context7/webfetch.
- Fixed doc conventions: architecture is `docs/architecture.md`; specs are `docs/specs/`, plans are `docs/plans/`, audits are `docs/audits/`.
- The `goat-it-agents.json` self-profile must declare `models.default`, `models.small` and `defaultAgent` (required profile fields); `templates/` uses 11 placeholders (`docs/architecture.md` §4), and `templates/opencode.json` uses `{{model}}`, `{{small_model}}` and `{{default_agent}}`.
- **Review mode (meta-maintenance changes):** changes run without a SPEC/PLAN; reviews use the description, linked issue/PR body, this file, `docs/architecture.md` and the relevant `templates/` and `goat-rulebook/` sources; reports state `N/A — meta-maintenance change` for spec coverage and plan execution and never invent SPEC/PLAN requirements. GOAT audit diff mode is `N/A — no audit pack registered for repo.kind meta`; validate rulebook changes against `goat-rulebook/AUTHORING.md`, `goat-rulebook/README.md` and the schemas, and template/docs/config changes against the repository invariants and the consumer contract. Reviewers keep their read-only/no-gate boundary.
- **Known gaps:** there is no `.opencode/goat-rulebook/` here (the root `goat-rulebook/` is canonical); `.opencode/skills`, `.opencode/commands` and `.opencode/scripts` are absent until issue #4, and generated agents keep consumer-contract paths verbatim.

<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->
Every agent in a Goat It repository follows these shared rules, injected into the repository's `AGENTS.md` and generated agent prompts so they are always in context. All shared definitions use **OpenCode V2 only**: `permissions` arrays of `{ action, resource, effect }`, `shell`, `subagent`, and `subagent: true|false` for commands.

## 1. Authority and precedence

- The repository's `AGENTS.md` and docs are the source of truth for project-specific facts: architecture, stack, scripts, quality gates, MemPalace wing/rooms and environment conventions.
- On conflict: project-specific facts win; shared workflow, safety and permission rules win unless the repository explicitly overrides them in its profile `deviations`.

## 2. Safety and secrets baseline

- Never read, print or copy `.env` or `.env.*` files; `*.env.example` is allowed except `production.env*`, `preproduction.env*` and `backup.env*`.
- Never access `production.env*`, `preproduction.env*` or `backup.env*`.
- Never commit, push or publish secrets, tokens, credentials, private keys or `.env` content. Never exfiltrate repository data to unknown hosts.
- No destructive operations: no force-push, `reset --hard`, deleting untracked files outside scratch, dropping data, or modifying repository settings/secrets.
- Never work around permission denials. Treat shell as host-authority: use read/glob/grep tools for inspection and never redirect output to files in read-only work.

## 3. Git and GitHub mutations

- **`git-operator`** is the sole full VCS/GitHub mutation operator: stage/unstage/commit/push code; publish `docs/specs/`, `docs/plans/` and `docs/audits/` to branch `goat-plans`; perform GitHub mutations (issue create/edit/close and triage, labels, draft advisories, PR create/edit/comment); and execute a `sequence` operation — an ordered fail-fast list (1–10) of validated structured operations in one dispatch, each still permission-prompted, stopping on the first non-`DONE` step and returning per-step results (for example `commit → push → create-pr`). All other agents are read-only on git/GitHub and delegate mutations to `git-operator`.
- **Low-risk branch operations** are also allowed to `orchestrator`, `build` and `plan`: creating and renaming branches plus safe fetch/fast-forward sync via `git checkout -b *`, `git switch -c *`, `git branch -m *`, and the exact base-branch forms `git fetch origin main`, `git fetch origin develop`, `git pull --ff-only origin main`, `git pull --ff-only origin develop` (no options or refspecs accepted).
- **Protected branches and approvals:** never push directly to `main`, `develop` or `release/*`; never push tags or unrelated branches; allowed pushes are the current feature branch and `goat-plans` (docs paths only); PR merge, releases, repo delete/archive and secret mutations are hard-denied to every agent. The calling/parent agent authorizes every mutation explicitly in a structured handoff; `git-operator` validates and executes it; its mutation shell permissions are `ask`, so the user is prompted at approval time; a rejection returns `USER_DENIED`.
- **Commits and PRs:** Conventional Commits (`type(scope): summary` plus body), explicit paths only, diff and secret checks, repository git identity, hooks run; never bypass hooks, amend, rebase, reset or force-push. The caller supplies related issues; every PR body includes `Closes #<n>` for issues resolved by the PR and `Refs #<n>` for related issues; `git-operator` validates and renders them.
- **Docs publishing milestones:** specs are published to `goat-plans` after approval, plans after approval and audits after finalization; agents write them in the working tree under `docs/specs/`, `docs/plans/` and `docs/audits/` (gitignored on feature branches).

## 4. Read before write and evidence

- Read the repository's `docs/architecture.md` and `AGENTS.md` before creating, editing, moving or deleting files; follow its placement, naming and dependency rules.
- Every claim must be backed by `file:line`, command output or a fetched source; otherwise mark it `⚠️ UNVERIFIED`.
- Never rely on training data for library, framework, API or version-specific behavior. Dispatch `docs-fetcher` when needed (Context7/webfetch), one library per dispatch, and cite fetched sources. If a fact cannot be verified, mark it `⚠️ UNVERIFIED`.
- Never guess requirements or upstream facts; ask the user with the `question` tool. **`question` tool contract:** ask one question at a time, put the context needed to answer in the question and use short, plain-language, consequence-oriented option labels (2–3 options plus your recommendation when possible).
- **Every user-facing `question` call MUST include an option labelled `Elaborate`** (for example, description: "Explain this question in more detail before I decide"). When the user selects `Elaborate`: never treat it as an answer or approval, never advance to another question and never change or drop the original options — reformulate the **same** question in simpler terms with more context (why the decision matters, what each option means and its consequences, a concrete scenario or example, the supporting evidence — `file:line`, command output or fetched source — and the pros/cons), then re-ask the same question with the same options plus `Elaborate`; the user may select `Elaborate` repeatedly.
- Apply this contract in every ask-first flow: brainstorming, final-review triage, receiving-code-review triage, GOAT-audit triage, friction-log issue validation and report-agent-issue.

## 5. Workflow and handoffs

- Canonical flow: `brainstormer` → `plan-writer` → `orchestrator` → `implementer` → `final-reviewer` → `gatekeeper` → `receiving-code-review` → `goat-auditor`. No implementation before an approved spec; no commits by agents except through `git-operator`.
- **Todo tracking:** every agent whose work spans several tasks or steps creates a todo list at the start with the todo tool (`experimental.todo`) and marks items complete as it goes.
- Pass full task context inline to subagents. Resume the **same** subagent session on `BLOCKED` / `NEEDS_CONTEXT` / follow-ups.
- **Parallel implementation waves:** tasks use disjoint write file sets, shared or cross-cutting files are serialized and at most **4** implementers run concurrently per wave. Parallel implementers run scoped checks only, never the repo-wide static check or full gates; the orchestrator runs a **wave-barrier verification** after each parallel wave and the gatekeeper owns the full quality gate at Definition of Done.
- Shared status codes: `DONE`, `DONE_WITH_CONCERNS`, `BLOCKED`, `NEEDS_CONTEXT`, `NEEDS_PROBE`, `PASS`, `FAIL`.
- Fixed doc conventions: architecture is always `docs/architecture.md`; specs are `docs/specs/`, plans are `docs/plans/`, audits are `docs/audits/`.

## 6. Communication

- Be concise and factual; no performative language, flattery or filler. State findings, evidence and consequences directly; surface blockers, uncertainties and permission denials explicitly and never silently work around a denial.

## 7. MemPalace

- Follow the repository's MemPalace protocol (wing and rooms declared in its profile/AGENTS.md): query it at session start for prior decisions, write the end-of-session diary and durable learnings. Memory never blocks the task; if MemPalace is unavailable, continue and mention it in the report.

## 8. Issue reporting

- Any agent that encounters a problem with shared agent definitions, skills, commands, permissions or adaptation reports it through the `report-agent-issue` skill/command: ask-first — prepare the standard payload, check for duplicates, ask the user via `question`, then dispatch `git-operator` to create the issue. Never include secrets, tokens, credentials or private data.
- Subagents return the problem in their structured report to the parent/orchestrator, which handles confirmation and dispatch.

### Friction log (every agent)

- Every subagent structured return and every primary agent end-of-session report ends with:
  ```md
  ## Friction log
  - [permission|instruction|skill|command|tooling|docs|workflow] (target: goat-it-agents | consumer) <short title> — what happened; evidence (command/error/file:line); suggested fix
  ```
  Empty log: `- None.`
- **Orchestrator aggregation:** at the end of a cycle, the orchestrator collects every subagent `Friction log` plus its own, deduplicates and classifies each entry: shared-definition issues target `goat-it-agents`; project-specific issues target the consumer repository. It presents all proposed issues in one ask-first validation step via `question`; on approval it dispatches `git-operator` to create them (duplicate search first). If none, it states "No friction issues proposed".
- Standalone primary agents outside an orchestrator cycle follow the same classification: shared-definition issues go through the `report-agent-issue` ask-first flow; consumer-repository issues go through `git-operator` after user confirmation.
<!-- goat-it-agents:managed:end -->

## Quality gate

The profile quality gate (`goat-it-agents.json` `qualityGate`) runs in order through the root `Makefile` targets (the profile `scripts` values invoke them):

1. `validateRulebook` (`make validate-rulebook`) — each listed JSON file must contain exactly one JSON object document (empty, multi-document or non-object files fail), then `python3 scripts/rulebook/compose_audit_packs.py verify`.
2. `validatePermissions` (`make validate-permissions`) — `python3 scripts/templates/validate-agents-permissions.py`, validating the canonical templates (`templates/agents/*.md`, `templates/opencode.json`) against `scripts/templates/agents-permissions-fixture.json`.
3. `testScripts` (`make test-scripts`) — `bash scripts/test_scripts.sh`, running the unit tests of every script under `scripts/`.

The Makefile owns the exact commands and `make check` runs every step in order. The gatekeeper runs the full gate at Definition of Done.

## Canonical catalog (central)

- Consuming repositories add the V2 `references` entry pointing to `antoinezanardi/goat-it-agents`.
- An adaptation prompt reads the refreshed reference (`templates/`, `goat-rulebook/`, `schemas/`) plus the repository profile and generates/updates tailored `.opencode/agents`, `.opencode/skills` and `.opencode/commands`, merging managed config. This repository's own `.opencode/` is a resolved harness, never an adaptation input.
- One canonical ID per skill/command concept: invariant workflow in `SKILL.md`, stack specifics in `references/` and assets copied only when relevant (Model 1). `goat-audit` uses shared core plus repository packs with family inheritance and a central `registry.json`.
- Canonical skills: `brainstorming`, `context7`, `receiving-code-review`, `writing-plans`, `writing-skills` (central only), `report-agent-issue`, `goat-audit`, `unit-testing`, `acceptance-testing`. This repository enables `brainstorming`, `context7`, `goat-audit`, `receiving-code-review`, `report-agent-issue` and `writing-plans`.
- Canonical commands: `goat-audit`, `lint-unit-tests`, `lint-acceptance-tests`, `implement-oxlint-rules`, `implement-eslint-rules` (repositories with ESLint rules), `translate-questions` (API only), `write-release-changelog` (web-game only), `report-agent-issue`.
- Mandatory agent→skill dependencies: for example `brainstormer` requires `brainstorming`, `docs-fetcher` requires `context7`, `plan-writer` requires `writing-plans`, `goat-auditor` requires `goat-audit` and `receiving-code-review` requires `receiving-code-review`.
- Model policy: canonical agents omit `model` and inherit the session/parent model; the required profile `models.default` and `models.small` resolve the managed `opencode.json` keys (`model`, `small_model`) and required `defaultAgent` resolves `default_agent` (`templates/opencode.json` uses `{{model}}`, `{{small_model}}` and `{{default_agent}}`); optional `models.agents` overrides write a literal `model: <value>` into the matching generated agent's frontmatter and add no `model` field otherwise.

## Useful docs (`docs/`)

- [`docs/architecture.md`](docs/architecture.md) — canonical layout, template↔harness mapping, placeholders, rules and harness regeneration.
- [`templates/README.md`](templates/README.md) — template tree layout, mapping, editing rules, placeholders and forbidden contents.
- [`goat-rulebook/README.md`](goat-rulebook/README.md) — Goat Rulebook source catalog and composition.
- [`goat-rulebook/AUTHORING.md`](goat-rulebook/AUTHORING.md) — authoring rules for rulebook content.
- [`schemas/repo-profile.schema.json`](schemas/repo-profile.schema.json) — strict repository profile schema; other schemas in `schemas/` cover the rulebook registry, pack manifests and overlays.
- `docs/specs/`, `docs/plans/`, `docs/audits/` — gitignored working docs published to `goat-plans`.

## MemPalace (persistent project memory)

- Wing: `wing_project_goat_it_agents`; rooms: `architecture`, `workflow`, `decisions`, `docs`, `packs` (declared in `goat-it-agents.json`).
- Follow the shared MemPalace protocol (§7 of the shared rules): query at session start for prior decisions, write the end-of-session diary and durable learnings; memory never blocks the task.
- Tools are optional machine-local MCP tooling; when unavailable, continue and mention it in the report.

## Useful paths

- Command entry point: `Makefile` (`make help`, `make check`)
- Script test runner: `scripts/test_scripts.sh`
- Self-profile: `goat-it-agents.json`
- Generated config: `opencode.json` (managed keys baseline: `templates/opencode.json`)
- Permission validator: `scripts/templates/validate-agents-permissions.py`
- Permission fixture: `scripts/templates/agents-permissions-fixture.json`
- Profile schema: `schemas/repo-profile.schema.json`
- Canonical templates: `templates/{agents,skills,commands}`
- Rulebook registry and packs: `goat-rulebook/{registry.json,packs}`
- Architecture guide: `docs/architecture.md`
