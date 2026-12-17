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
