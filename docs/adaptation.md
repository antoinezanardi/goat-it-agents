# Consuming `goat-it-agents` — adaptation guide (Option A)

`goat-it-agents` is a **V2 reference repository**, not a sync script. Each consuming repository reads it through an OpenCode V2 `references` entry and uses a prompt-driven adaptation step to generate/update its own tailored `.opencode/agents`, `.opencode/skills` and `.opencode/commands`. The canonical definitions live in this repository's `templates/` tree (layout and mapping in `docs/architecture.md`); this repository's own `.opencode/` is a resolved harness and is never an adaptation input.

## 1. Declare the reference in each consuming repository

In the consuming repository's `opencode.json` (managed merge target):

```jsonc
{
  "references": {
    "goat-it-agents": {
      "repository": "antoinezanardi/goat-it-agents",
      "branch": "main",
      "description": "Canonical Goat It agents, skills, commands and adaptation guide"
    }
  }
}
```

OpenCode clones/refreshes the reference into its shared global cache (`~/.local/share/opencode/repos/github.com/antoinezanardi/goat-it-agents@main`). The shared permission baseline already allows reading that path through `external_directory` and `read`; agents can otherwise read it as normal reference context.

References do **not** auto-register agents, skills or commands. They are the canonical inputs to adaptation.

## 2. Declare the repository profile

Place `goat-it-agents.json` at the repository root. It is validated against `schemas/repo-profile.schema.json` (strict, every field documented) plus the semantic validator. Fields summary:

| Field | Purpose |
|---|---|
| `schemaVersion` | Contract version (`1`). |
| `repo.slug`, `repo.kind`, `repo.description`, `repo.baseBranch`, `repo.stack` | Repository identity and stack vocabulary used in adapted prompts. `kind` is `api`, `web` or `infra` for consuming repositories (`meta` exists only for the central repository's `goat-it-agents.json` self-profile); `baseBranch` is the branch feature branches start from and PRs target, and the schema restricts it to `develop` or `main` (`develop` for repositories with a development integration branch such as api/web, `main` for repositories that only have a main branch including infra and the central repo). |
| `agents.enabled` | Explicit canonical agent allow-list. |
| `skills.enabled` | Explicit canonical skill allow-list. Mandatory `agent → skills` dependencies are validated. |
| `slashCommands.enabled` | Optional canonical command allow-list; omit `slashCommands` when the repository has no commands (a missing entry is treated as an empty allow-list). |
| `scripts` | Named shell commands (lowerCamelCase keys). |
| `qualityGate` | Ordered script keys executed by the gatekeeper. Cross-validated against `scripts`. |
| `models` | Optional `provider/model[#variant]` overrides (`default`, `agents`). Canonical agents omit `model` and inherit unless overridden here. |
| `memory` | MemPalace `enabled`, `wing`, `rooms`. |
| `permissions` | Optional narrow `extraShellAllow`, `extraEditAllow`, `extraReadDeny`. |
| `deviations` | Per-agent verbatim local deltas `[{ agent, text }]`. |
| `issueReporting.enabled` | Enables the ask-first agent-problem issue flow. |

Explicitly **not** in the profile:
- **No `capabilities`**: all variation derives from `repo.kind`, `agents.enabled`, `skills.enabled`, optional `slashCommands.enabled` (when declared) and `scripts`/`qualityGate`. This avoids contradictory flags.
- **No `paths`**: conventions are fixed — architecture is `docs/architecture.md`, specs are `docs/specs/`, plans are `docs/plans/`, audits are `docs/audits/`.

## 3. Adaptation step

The adaptation prompt (run in the consuming repository) must:

1. Read the refreshed `goat-it-agents` reference (its `templates/` tree, `goat-rulebook/` and `schemas/`) plus the repo's `goat-it-agents.json`, `AGENTS.md`, `docs/architecture.md` and existing `.opencode/` files.
2. Validate the profile against `schemas/repo-profile.schema.json` and semantic rules:
   - every qualityGate entry exists in `scripts`;
   - every enabled agent has its required skills enabled (see mapping in `AGENTS.md` / central catalog);
   - every declared skill/command is applicable to the repo kind (a missing `slashCommands` is treated as an empty allow-list);
   - model references match `provider/model[#variant]`.
3. Resolve the `goat-audit` pack chain for `repo.slug` using the central `registry.json`.
4. Generate/update tailored `.opencode/agents` (from `templates/agents/`), `.opencode/skills` (from `templates/skills/`; Model 1: invariant `SKILL.md` + relevant stack `references/` and assets), and `.opencode/commands` (from `templates/commands/`) only for declared commands (canonical + stack variants), and merge managed keys from the reference's `templates/opencode.json` (`model`, `small_model`, `default_agent`, `experimental`, shared `permissions`, hard `policies`) while preserving repo-specific keys (`plugins`, `references`, MCP, local models/permissions). Write the shared rules from `templates/shared-rules.md` into the managed block of the repository's `AGENTS.md`. Show the diff for validation.
5. Record provenance and a generated lock file `.opencode/goat-it-agents.lock.json`:
   - upstream commit/version read from the reference;
   - `schemaVersion`, profile hash;
   - managed files and hashes;
   - adapted-at timestamp and explicit deviations.
6. Never overwrite repo-owned files that are not listed as managed; only copy definitions from the canonical catalog/allow-lists in this reference (the adapter detects outdated or non-canonical items in consuming repositories).

## 4. Permissions baseline and model policy

- **Managed base `templates/opencode.json`**: shared defaults (`model`, `small_model`, `default_agent`, `experimental.todo`, `experimental.subagent_depth`), shared `permissions` baseline (external directory handling, `.env` read/edit denies with `.env.example` allow, production/preproduction/backup env denies, `.git` edit deny, reference cache read allow) and hard `policies` (shell secret denies, merge/release/repo/secret mutations, force-push, hook bypass, hard reset).
- **Model policy M2**: canonical agents never pin a model; generated agents get `model:` only when `models.default` / `models.agents` override them.
- **Git/GitHub mutations**: `git-operator` is the sole full mutation operator; `orchestrator`, `build` and `plan` may create/rename branches and fetch/fast-forward pull via `git checkout -b *`, `git switch -c *`, `git branch -m *`, and the exact base-branch forms `git fetch origin main`, `git fetch origin develop`, `git pull --ff-only origin main`, `git pull --ff-only origin develop` (no options or refspecs accepted). See `AGENTS.md` §3.

## 5. Docs publishing to `goat-plans`

- Agents write specs, plans and audits under `docs/specs/`, `docs/plans/`, `docs/audits/` in the normal working tree (gitignored on feature branches).
- Publishing to the dedicated `goat-plans` branch happens at milestones by dispatching `git-operator`:
  - `brainstormer` after spec approval → `docs/specs/<file>`;
  - `plan-writer` after plan approval → `docs/plans/<file>`;
  - `goat-auditor` after audit/decision finalization → `docs/audits/...`;
  - `orchestrator` as needed.
- `git-operator` validates that only docs paths are included and asks the user at the permission prompt. There is no dedicated publish command.

## 6. Issue reporting

Agents report problems with shared definitions via the core `report-agent-issue` skill/command (enabled in every repository): prepare the payload, check duplicates, ask the user, then dispatch `git-operator` for `gh issue create --repo antoinezanardi/goat-it-agents ...`. See `AGENTS.md` §9. All issue triage writes (including `goat-auditor`) also go through `git-operator`.

## 7. Dogfooding: generating this repository's harness

The central repository's `goat-it-agents.json` self-profile (`repo.kind: meta`, `repo.baseBranch: main`) drives a one-off, manual generation of its own live harness from `templates/`. The adaptation prompt is not implemented yet, so the result is allowed to be imperfect; there is no lock file and no template-to-harness sync check (accepted risks, see `docs/architecture.md`).

Procedure (re-run after every template change):

1. For every agent in `agents.enabled`: take `templates/agents/<id>.md`, resolve the 8 placeholders from the self-profile (table in `docs/architecture.md`) and write the result to `.opencode/agents/<id>.md`; change nothing else. Never empty `.opencode/agents/` mid-change: rewrite files in place.
2. `opencode.json`: managed keys from `templates/opencode.json` plus repository-specific keys (none today).
3. `AGENTS.md`: copy `templates/shared-rules.md` verbatim between the `<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->` and `<!-- goat-it-agents:managed:end -->` markers; the rest of the file (project facts, adaptation and maintenance sections) is meta-specific and maintained by hand.

Rules: edit templates, never generated output; no `.opencode/` directory, `AGENTS.md`/`CLAUDE.md` file or nested config under `templates/` (OpenCode auto-discovers them); the review mode for meta-maintenance changes and the known gaps live in the root `AGENTS.md` ("Project facts (meta repository)") and `docs/architecture.md`.
