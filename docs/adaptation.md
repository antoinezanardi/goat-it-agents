# Consuming `goat-it-agents` — adaptation guide (Option A)

`goat-it-agents` is a **V2 reference repository**, not a sync script. Each consuming repository reads it through an OpenCode V2 `references` entry and uses a prompt-driven adaptation step to generate/update its own tailored `.opencode/agents`, `.opencode/skills` and `.opencode/commands`.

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

1. Read the refreshed `goat-it-agents` reference plus the repo's `goat-it-agents.json`, `AGENTS.md`, `docs/architecture.md` and existing `.opencode/` files.
2. Validate the profile against `schemas/repo-profile.schema.json` and semantic rules:
   - every qualityGate entry exists in `scripts`;
   - every enabled agent has its required skills enabled (see mapping in `AGENTS.md` / central catalog);
   - every declared skill/command is applicable to the repo kind (a missing `slashCommands` is treated as an empty allow-list);
   - model references match `provider/model[#variant]`.
3. Resolve the `goat-audit` pack chain for `repo.slug` using the central `registry.json`.
4. Generate/update tailored `.opencode/agents`, `.opencode/skills` (Model 1: invariant `SKILL.md` + relevant stack `references/` and assets), and `.opencode/commands` only for declared commands (canonical + stack variants), and merge managed keys from `opencode.json` (`model`, `small_model`, `default_agent`, `experimental`, shared `permissions`, hard `policies`) while preserving repo-specific keys (`plugins`, `references`, MCP, local models/permissions). Show the diff for validation.
5. Record provenance and a generated lock file `.opencode/goat-it-agents.lock.json`:
   - upstream commit/version read from the reference;
   - `schemaVersion`, profile hash;
   - managed files and hashes;
   - adapted-at timestamp and explicit deviations.
6. Never overwrite repo-owned files that are not listed as managed; only copy definitions from the canonical catalog/allow-lists in this reference (the adapter detects outdated or non-canonical items in consuming repositories).

## 4. Permissions baseline and model policy

- **Managed base `opencode.json`**: shared defaults (`model`, `small_model`, `default_agent`, `experimental.todo`, `experimental.subagent_depth`), shared `permissions` baseline (external directory handling, `.env` read/edit denies with `.env.example` allow, production/preproduction/backup env denies, `.git` edit deny, reference cache read allow) and hard `policies` (shell secret denies, merge/release/repo/secret mutations, force-push, hook bypass, hard reset).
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

## 7. Central meta-repository self-profile and review mode

The central repository's `goat-it-agents.json` self-profile exists at the root (`repo.kind: meta`, `repo.baseBranch: main`). `AGENTS.md` §12 is the single meta-mode reference that all agents read; `.opencode/agents/*.md` definitions remain canonical templates. Summary:

| Placeholder | Self-profile source (`goat-it-agents.json`) | Current value |
|---|---|---|
| `{{repo.description}}` | `repo.description` | `Canonical Goat It agents, skills, commands, Goat Rulebook and adaptation reference repository.` |
| `{{repo.stack}}` | non-null `repo.stack` fields joined | `Markdown/YAML/JSON · OpenCode V2` |
| `{{repo.baseBranch}}` | `repo.baseBranch` | `main` |
| `{{repo.slug}}` | `repo.slug` | `goat-it-agents` |
| `{{memory.wing}}` | `memory.wing` | `wing_project_goat_it_agents` |
| `{{memory.rooms}}` | `memory.rooms` | `architecture, workflow, decisions, docs, packs` |
| `{{qualityGate}}` | `qualityGate` keys joined from `scripts` | `validateRulebook, validatePermissions` |
| `{{skills.enabled}}` | `skills.enabled` joined | `brainstorming, context7, goat-audit, receiving-code-review, report-agent-issue, writing-plans` |

- Never treat a placeholder as a real branch, owner or memory wing/room.
- **Path mapping:** `docs/architecture.md` → `AGENTS.md` + `docs/adaptation.md` (plus `goat-rulebook/README.md`/`AUTHORING.md` for rulebook work); `.opencode/goat-rulebook/` → root `goat-rulebook/` (`shared/`, `families/`, `packs/`, `registry.json`, `README.md`, `AUTHORING.md`).
- **Review/audit mode:** meta maintenance changes run without a SPEC/PLAN; reviews use `DESCRIPTION` + linked issue/PR body + `AGENTS.md` + `docs/adaptation.md` + relevant `goat-rulebook/` sources, reporting Spec coverage / Plan execution as `N/A — meta-maintenance change` and GOAT audit diff mode as `N/A — no audit pack registered for repo.kind meta`. Validate rulebook changes against `goat-rulebook/AUTHORING.md`, `goat-rulebook/README.md` and schemas; validate agent/docs/config changes against repository invariants and the consumer contract.
