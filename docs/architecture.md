# Architecture — goat-it-agents (central meta repository)

`antoinezanardi/goat-it-agents` is the canonical, public reference for Goat It agents, skills, commands, permission baselines, the Goat Rulebook and the adaptation rules consumed by every Goat It repository. All definitions use OpenCode V2 only. The repository has no application code: it ships Markdown, YAML and JSON definitions plus a few validation scripts. Its own live harness (`.opencode/agents/`, root `opencode.json`, the managed block of `AGENTS.md`) is generated from the canonical definitions in `templates/` (dogfooding), so the canonical definitions themselves never carry repository-specific values.

## Repository layout

| Path | Responsibility | Edited by hand? |
|---|---|---|
| `templates/` | Canonical, placeholder-bearing definitions: `agents/<id>.md`, `shared-rules.md`, managed `opencode.json`; `skills/` and `commands/` are reserved for future canonical skills and commands. | Yes |
| `goat-rulebook/` | Goat Rulebook source catalog: `shared/`, `families/`, `packs/`, `registry.json`, `README.md`, `AUTHORING.md`. | Yes |
| `schemas/` | Strict JSON Schemas: repository profile, rulebook registry, pack manifest and overlay. | Yes |
| `docs/` | `architecture.md` (this file) and `adaptation.md`. `docs/specs/`, `docs/plans/` and `docs/audits/` are gitignored working docs published to the `goat-plans` branch by `git-operator`. | Yes |
| `scripts/` | `scripts/templates/validate-agents-permissions.py` and `scripts/templates/permissions-fixtures.json` (permission validator and its fixtures). | Yes |
| `.opencode/agents/` | Generated harness: the agents this repository actually runs, with placeholders resolved. Regenerate from `templates/`. | No |
| `opencode.json` (root) | Managed keys generated from `templates/opencode.json`; no repository-specific keys today. | No (managed keys) |
| `AGENTS.md` | Meta project facts and maintenance sections by hand; the managed block is generated from `templates/shared-rules.md`. | Partly (outside the managed block) |
| `goat-it-agents.json` | Self-profile (`repo.kind: meta`, `repo.baseBranch: main`) driving generation and the quality gate. | Yes |
| `.github/ISSUE_TEMPLATE/` | GitHub issue forms for this repository. | Yes |

## Template ↔ harness mapping

| Template (source) | Generated into a repository (consumer or this one) |
|---|---|
| `templates/agents/<id>.md` | `.opencode/agents/<id>.md`, placeholders resolved, enabled agents only |
| `templates/skills/<id>/**` | `.opencode/skills/<id>/**` (Model 1: invariant `SKILL.md` + relevant `references/` and assets) |
| `templates/commands/<name>.md` | `.opencode/commands/<name>.md` |
| `templates/opencode.json` | `opencode.json` managed keys, merged with repository-specific keys |
| `templates/shared-rules.md` | Managed shared-rules block of `AGENTS.md` |
| `goat-rulebook/` (stays at the repository root, composed via `registry.json`) | `.opencode/goat-rulebook/` (not generated for this repository; use the root `goat-rulebook/`) |

`templates/scripts/` does not exist. The source location of `.opencode/scripts/*` (for example `publish-docs.sh`, `fetch-pr-review-threads.sh`) is deferred to issue #4.

## Placeholders

Templates keep exactly these 8 placeholders literal. They resolve from the root `goat-it-agents.json` self-profile; the last column is the value resolved for this repository.

| Placeholder | Source field | Value for this repository |
|---|---|---|
| `{{repo.description}}` | `repo.description` | `Canonical Goat It agents, skills, commands, Goat Rulebook and adaptation reference repository.` |
| `{{repo.stack}}` | non-null `repo.stack` fields joined | `Markdown/YAML/JSON · OpenCode V2` |
| `{{repo.baseBranch}}` | `repo.baseBranch` | `main` |
| `{{repo.slug}}` | `repo.slug` | `goat-it-agents` |
| `{{memory.wing}}` | `memory.wing` | `wing_project_goat_it_agents` |
| `{{memory.rooms}}` | `memory.rooms` | `architecture, workflow, decisions, docs, packs` |
| `{{qualityGate}}` | `qualityGate` keys joined from `scripts` | `validateRulebook, validatePermissions` |
| `{{skills.enabled}}` | `skills.enabled` joined | `brainstorming, context7, goat-audit, receiving-code-review, report-agent-issue, writing-plans` |

Never treat a placeholder as a real branch, owner or memory wing/room. Files in the generated harness contain no placeholder.

## Rules

- **Edit rule.** Edit `templates/`, then regenerate the harness following `docs/adaptation.md` §7. Never hand-edit `.opencode/**`, the managed keys of root `opencode.json` or the managed block of `AGENTS.md`.
- **Forbidden in `templates/`.** No `.opencode/` directory, no file named `AGENTS.md` or `CLAUDE.md`, no `opencode.json` or `opencode.jsonc` in any subdirectory (the baseline `templates/opencode.json` is the only config file there; OpenCode would load it only if a session's working directory were `templates/` itself). The root `opencode.json` must not use an `instructions` glob that matches `templates/`. Reason: OpenCode V2 discovers agents, skills and commands only inside `.opencode` directories (walking up from the working directory), but auto-loads nested `AGENTS.md`/`CLAUDE.md` files when files below them are read, which would inject placeholder-bearing rules into context. Sources: <https://opencode.ai/docs/rules/>, <https://opencode.ai/docs/agents/> (checked against OpenCode v2.6.1). The exact nested-file matching rule (file-name matching, case sensitivity, whether `grep`/`glob` alone triggers the load) is ⚠️ UNVERIFIED, so both names are avoided.
- **Shared-rule numbering.** Sections `§1`–`§9` in `templates/shared-rules.md` are cited by agents and by the rulebook (`AGENTS.md §1`, `§3`, `§4`, `§8`, `§9`) and must not be renumbered. Unnumbered meta sections follow the managed block in `AGENTS.md`.
- **Placement of new things.**
  - New agent: `templates/agents/<id>.md`, the `agents.enabled` enum in the profile schema, and coverage in the permission validator and its fixtures.
  - New skill: `templates/skills/<id>/SKILL.md` (plus `references/` and assets when stack-specific).
  - New command: `templates/commands/<name>.md` and the `slashCommands` enum in the profile schema.
  - Rulebook content: `goat-rulebook/`, following `goat-rulebook/AUTHORING.md`.
  - Schema changes: `schemas/`; `jq empty` over the schemas runs in the quality gate.
- **V2 only.** Every definition uses OpenCode V2 conventions: `permissions` arrays of `{ action, resource, effect }`, `shell`, `subagent`.
- **File-command exception.** Only the `implementer` may run `mkdir`/`cp`/`mv` (`allow`) and `rm` (`ask`); the validator fixtures (`implementerExemptions`, `implementerAllowed`, `implementerAsked` in `scripts/templates/permissions-fixtures.json`) pin it. The repository boundary is not enforced for these commands: shell rules match raw command text and `external_directory` only inspects `cd`-family targets and the working directory (verified against OpenCode v2.6.1: https://opencode.ai/docs/permissions "Directories"; `packages/core/src/shell/parse.ts:12,212-217` and `packages/core/src/shell/permissions.ts:50` at tag v2.6.1); the user accepted this risk (D10, see `AGENTS.md` §8). OpenCode V2 defaults `external_directory` to allow; the `ask` rule in `templates/opencode.json:11` is an explicit opt-in that covers only the working directory and `cd` targets, not the path arguments of these commands.

## Validation

Quality gate order (profile `qualityGate`):

1. `validateRulebook` — `jq empty` over the rulebook registry, the schemas, the pack manifest and the permission fixtures.
2. `validatePermissions` — `python3 scripts/templates/validate-agents-permissions.py`, which validates `templates/agents/*.md` and `templates/opencode.json` against `scripts/templates/permissions-fixtures.json`.

There is no template-to-harness sync check and no lock file yet (accepted risk; revisit when the adaptation prompt exists). The one-off scoped checks used while generating the harness are: no literal `{{` in `.opencode/agents/*.md`, and a template-vs-harness diff limited to placeholder lines.

## Known gaps

- No `.opencode/goat-rulebook/` for this repository; use the root `goat-rulebook/`.
- `.opencode/skills`, `.opencode/commands` and `.opencode/scripts` are absent until issue #4. Generated agents keep those consumer-contract paths verbatim, so references to them dangle.
- Resolved agent descriptions read awkwardly because `repo.description` is a full sentence and no tailoring is performed.
- No `.opencode/goat-it-agents.lock.json` for this repository.
- Templates, harness and the managed block of `AGENTS.md` duplicate content; drift is possible after a template edit until the harness is regenerated.

## Review mode (meta-maintenance changes)

Meta-maintenance changes run without a SPEC/PLAN; reports state `N/A — meta-maintenance change` for spec coverage and plan execution. The review inputs, the GOAT audit diff mode (`N/A` for `repo.kind: meta`) and the validation targets are defined in the "Project facts (meta repository)" section of the root `AGENTS.md`.
