# Architecture — goat-it-agents (central meta repository)

`antoinezanardi/goat-it-agents` is the canonical, public reference for Goat It agents, skills, commands, permission baselines, the Goat Rulebook and adaptation rules consumed by every Goat It repository. This guide is the canonical reference for the repository's definitions, layout, template↔harness mapping, placeholders and rules. The repository has no application code: it ships Markdown, YAML and JSON definitions plus validation scripts. Its own live harness (`.opencode/agents/`, the managed keys of root `opencode.json` and the managed block of `AGENTS.md`) is generated from the canonical templates in `templates/`. All definitions use OpenCode V2 only.

## Table of Contents

- [Audience](#audience)
- [Related guides](#related-guides)
- [1. Purpose and vocabulary](#1-purpose-and-vocabulary)
- [2. Repository layout and placement](#2-repository-layout-and-placement)
- [3. Template ↔ harness mapping](#3-template--harness-mapping)
- [4. Placeholders](#4-placeholders)
- [5. Rules](#5-rules)
- [6. Validation](#6-validation)
- [7. Accepted risks and known gaps](#7-accepted-risks-and-known-gaps)
- [8. Regenerating this repository's harness](#8-regenerating-this-repositorys-harness)
- [9. Agent and workflow compliance](#9-agent-and-workflow-compliance)
- [Framework references](#framework-references)

## Audience

Contributors, maintainers and agents.

## Related guides

- [`templates/README.md`](../templates/README.md) — template tree layout, mapping, editing rules, placeholders and forbidden contents.
- [`goat-rulebook/README.md`](../goat-rulebook/README.md) — Goat Rulebook source catalog and composition.
- [`goat-rulebook/AUTHORING.md`](../goat-rulebook/AUTHORING.md) — rulebook authoring standard.
- [`AGENTS.md`](../AGENTS.md) — project instructions and shared rules.
- [`schemas/repo-profile.schema.json`](../schemas/repo-profile.schema.json) — strict repository profile schema; other schemas in [`schemas/`](../schemas/).

## 1. Purpose and vocabulary

This guide owns repository layout, placement, the template↔harness mapping, placeholders and the rules that keep canonical definitions separate from generated output.

| Term | Meaning |
|---|---|
| **Template** | Canonical, placeholder-bearing source under `templates/` (agent definitions, shared rules, managed config baseline). |
| **Harness** | The generated live OpenCode files this repository runs: `.opencode/agents/`, the managed keys of root `opencode.json` and the managed block of `AGENTS.md`. |
| **Placeholder** | A `{{...}}` token in a template resolved from the root self-profile (§4). |
| **Managed block** | The HTML-comment-delimited shared-rules block in `AGENTS.md`, bounded by `<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->` and `<!-- goat-it-agents:managed:end -->`, generated verbatim from `templates/shared-rules.md`. |
| **Self-profile** | Root `goat-it-agents.json` with `repo.kind: meta`, used to resolve placeholders for this repository and define its quality gate. |
| **Consuming repository** | A Goat It repository adapted from this reference: it owns a `goat-it-agents.json` profile and generates its own `.opencode/`, managed `opencode.json` keys and managed `AGENTS.md` block. |

## 2. Repository layout and placement

### 2.1 Top-level layout

| Path | Responsibility |
|---|---|
| `templates/` | Canonical, placeholder-bearing definitions: `agents/<id>.md`, `shared-rules.md`, managed `opencode.json`; `skills/` and `commands/` are reserved. |
| `goat-rulebook/` | Goat Rulebook source catalog: `shared/` (including audit modules), `families/`, `packs/`, `registry.json`, `README.md`, `AUTHORING.md`. |
| `schemas/` | Strict JSON Schemas: repository profile, rulebook registry, pack manifest, pack pointers and overlay. |
| `README.md` | Repository presentation with logo; links to the main guides. |
| `Makefile` | Command entry point: `make help`, `make check` and one target per quality-gate step; owns the exact commands invoked by profile `scripts`. |
| `docs/` | `architecture.md` (this file) and `assets/`; `docs/specs/`, `docs/plans/` and `docs/audits/` are gitignored working docs published to the `goat-plans` branch by `git-operator`. |
| `docs/assets/` | Static assets used by `README.md` (logo). |
| `scripts/` | Validation scripts, tests and fixture data supporting the quality gate: `templates/` (permission validator), `rulebook/` (`compose_audit_packs.py` and its unit tests) and `test_scripts.sh` (runs every script test). |
| `.opencode/agents/` | Generated harness agents this repository runs, with placeholders resolved; regenerate from `templates/` (never hand-edit). |
| `AGENTS.md` | Meta project instructions by hand plus the generated managed shared-rules block from `templates/shared-rules.md`. |
| `goat-it-agents.json` | Self-profile (`repo.kind: meta`, `repo.baseBranch: main`) driving generation and the quality gate. |

### 2.2 Placement of new things

- New agent: `templates/agents/<id>.md`, plus the canonical agent-ID enums in the profile schema (`agents.enabled`, `defaultAgent`, `models.agents` keys and `deviations.agent`), coverage in the validator fixtures, and — for a visible primary-capable agent — a matching `allOf` `if`/`then` membership branch in `schemas/repo-profile.schema.json` (only visible primary-capable agents belong in `defaultAgent`).
- New skill: `templates/skills/<id>/SKILL.md` (plus `references/` and assets when stack-specific).
- New command: `templates/commands/<name>.md`, plus the `slashCommands` enum in the profile schema.
- Rulebook content: `goat-rulebook/` following [`goat-rulebook/AUTHORING.md`](../goat-rulebook/AUTHORING.md).
- Schema changes: `schemas/` (the quality gate requires every listed JSON file to contain exactly one JSON object document).
- Docs: `docs/`, with `docs/architecture.md` canonical.
- Shared audit check: `goat-rulebook/shared/audit/modules/<module>/<code>.md` (`<code>` = lowercase category code).
- Pack-only audit check and category header: `goat-rulebook/packs/<slug>/audit/references/*.md`; per-check `Look` globs and decision docs: `goat-rulebook/packs/<slug>/audit/pointers.json`.
- Template validation scripts and fixtures: `scripts/templates/`; rulebook composition and verification: `scripts/rulebook/`; script tests live beside their scripts as `test_*.py` and run through `scripts/test_scripts.sh`.
- Repository commands: root `Makefile` targets backed by `scripts/` entry points; profile `scripts` invoke the targets.

## 3. Template ↔ harness mapping

| Template (source) | Generated into a repository (consumer or this one) |
|---|---|
| `templates/agents/<id>.md` | `.opencode/agents/<id>.md`, placeholders resolved, enabled agents only |
| `templates/skills/<id>/**` | `.opencode/skills/<id>/**` (Model 1: invariant `SKILL.md` + relevant stack references/assets) |
| `templates/commands/<name>.md` | `.opencode/commands/<name>.md` |
| `templates/opencode.json` | root `opencode.json` managed keys, merged with repository-specific keys |
| `templates/shared-rules.md` | managed shared-rules block of `AGENTS.md` |
| `goat-rulebook/` (stays at the repository root, composed via `registry.json`) | `.opencode/goat-rulebook/` (not generated for this repository; use the root `goat-rulebook/`) |

## 4. Placeholders

Templates keep exactly these 11 placeholders literal. They resolve from the root `goat-it-agents.json` self-profile; profile `models.default`, `models.small` and `defaultAgent` are required fields (no fallbacks); the last column is the value resolved for this repository. Never treat a placeholder as a real branch, owner or memory wing/room. Generated harness files contain no placeholder.

| Placeholder | Source field | Value for this repository |
|---|---|---|
| `{{repo.description}}` | `repo.description` | `Canonical Goat It agents, skills, commands, Goat Rulebook and adaptation reference repository` |
| `{{repo.stack}}` | non-null `repo.stack` fields joined | `Markdown/YAML/JSON · OpenCode V2` |
| `{{repo.baseBranch}}` | `repo.baseBranch` | `main` |
| `{{repo.slug}}` | `repo.slug` | `goat-it-agents` |
| `{{memory.wing}}` | `memory.wing` | `wing_project_goat_it_agents` |
| `{{memory.rooms}}` | `memory.rooms` | `architecture, workflow, decisions, docs, packs` |
| `{{qualityGate}}` | `qualityGate` keys joined from `scripts` | `validateRulebook, validatePermissions, testScripts` |
| `{{skills.enabled}}` | `skills.enabled` joined | `brainstorming, context7, goat-audit, receiving-code-review, report-agent-issue, writing-plans` |
| `{{model}}` | `models.default` (required) | `opencode-go/deepseek-v4.1-flash` |
| `{{small_model}}` | `models.small` (required) | `opencode-go/deepseek-v4.1-flash` |
| `{{default_agent}}` | `defaultAgent` (required) | `orchestrator` |

The last three placeholders are used in `templates/opencode.json` to produce the resolved keys of root `opencode.json`.

## 5. Rules

- **Edit rule.** Edit `templates/`, then regenerate the harness following §8. Never hand-edit `.opencode/**`, the managed keys of root `opencode.json` or the managed block of `AGENTS.md`.
- **Forbidden in `templates/`.** No `.opencode/` directory; no file named `AGENTS.md` or `CLAUDE.md`; no `opencode.json` or `opencode.jsonc` in any subdirectory (the baseline `templates/opencode.json` is the only config file); root `opencode.json` never uses an `instructions` glob matching `templates/`. Reason: OpenCode V2 discovers agents, skills and commands only inside `.opencode` directories, but auto-loads nested `AGENTS.md`/`CLAUDE.md` instruction files when files below them are read, which would inject placeholder-bearing rules. Details and sources: [`templates/README.md`](../templates/README.md).
- **Shared-rule numbering.** Sections `§1`–`§8` in `templates/shared-rules.md` are numbered and cited by agents and the rulebook (for example `AGENTS.md` §1, §4, §7, §8); do not renumber them. Unnumbered meta sections follow the managed block in `AGENTS.md`.
- **V2 only.** Every definition uses OpenCode V2 conventions: `permissions` arrays of `{ action, resource, effect }`, `shell`, `subagent`, and `subagent: true|false` for commands.

## 6. Validation

The profile quality gate (`goat-it-agents.json` `qualityGate`) runs in order through the root `Makefile` targets (the profile `scripts` values invoke them):

1. `validateRulebook` (`make validate-rulebook`) — each listed JSON file must contain exactly one JSON object document (empty, multi-document or non-object files fail), then `python3 scripts/rulebook/compose_audit_packs.py verify`.
2. `validatePermissions` (`make validate-permissions`) — `python3 scripts/templates/validate-agents-permissions.py`, validating the canonical templates (`templates/agents/*.md`, `templates/opencode.json`) against `scripts/templates/agents-permissions-fixture.json`.
3. `testScripts` (`make test-scripts`) — `bash scripts/test_scripts.sh`, running the unit tests of every script under `scripts/`.

The Makefile owns the exact commands and `make check` runs every step in order; the gatekeeper runs the full gate at Definition of Done. There is no template-to-harness sync check (accepted risk), and no lock file is used: `.opencode/goat-it-agents.lock.json` is not generated or committed.

## 7. Accepted risks and known gaps

- No `.opencode/goat-rulebook/` for this repository; use the root `goat-rulebook/`.
- `.opencode/skills`, `.opencode/commands` and `.opencode/scripts` are absent until issue #4. Generated agents keep consumer-contract paths verbatim, so references to them dangle.
- No `.opencode/goat-it-agents.lock.json` (lock files are not used) and no template-to-harness sync validator (user decision D4 / accepted risk). Templates, the harness and the managed block of `AGENTS.md` duplicate content, so drift is possible after a template edit until the harness is regenerated.
- **D10 file-command exception.** Only the `implementer` may run `mkdir`/`cp`/`mv` (`allow`) and `rm` (`ask`); every other agent denies all four. The validator fixtures (`implementerExemptions`, `implementerAllowed`, `implementerAsked` in `scripts/templates/agents-permissions-fixture.json`) pin this. Shell rules match raw command text, and OpenCode V2 `external_directory` only inspects `cd`-family targets and the working directory, not the path arguments of these commands (verified against OpenCode v2.6.1; see the permissions docs link in Framework references), so the repository boundary is not enforced for them. The user accepted this risk (D10) on 2026-12-17; implementer instructions forbid paths outside the repository, `.git/`, `.env*` and files outside task ownership.

## 8. Regenerating this repository's harness

The self-profile `goat-it-agents.json` (`repo.kind: meta`, `repo.baseBranch: main`) drives manual generation of this repository's harness from `templates/`. The adaptation prompt is not implemented yet, lock files are not used, and there is no template-to-harness sync check (accepted risk §7), so the result is allowed to be imperfect. Re-run after every template change and after any change to self-profile values used by templates or generation (the §4 placeholder sources plus `agents.enabled` and `models.agents`; for example a `models.default` change requires regenerating the managed `opencode.json` `model` key):

1. For every agent in `agents.enabled`: take `templates/agents/<id>.md`, resolve the placeholders used there from the self-profile (table §4), and apply the optional per-agent model override: if `models.agents` has an entry for `<id>`, set a top-level `model: <value>` field in the generated agent's YAML frontmatter (for example immediately after `description`, replacing any existing `model:`); when no `models.agents` entry exists for `<id>`, add no `model` field so model inheritance is preserved. Write the result to `.opencode/agents/<id>.md`; leave the rest of the template unchanged. After all enabled agents are written in place, delete any stale `.opencode/agents/<id>.md` whose `<id>` is not in `agents.enabled` (the directory is generated and must contain enabled agents only). Never empty `.opencode/agents/` mid-change: write enabled files in place first, then remove stale files.
2. Root `opencode.json`: resolve `templates/opencode.json` placeholders `{{model}}`, `{{small_model}}`, `{{default_agent}}` from the required profile fields `models.default`, `models.small` and `defaultAgent`, plus any repository-specific keys (none today); the result contains concrete values, no placeholders.
3. `AGENTS.md`: replace the text between `<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->` and `<!-- goat-it-agents:managed:end -->` with `templates/shared-rules.md` verbatim (byte-identical, no extra lines); the meta sections outside the markers are maintained by hand.

Rules reminder: edit templates, never generated output; no `.opencode/` directory, `AGENTS.md`/`CLAUDE.md` file or nested config under `templates/`; review mode lives in [`AGENTS.md`](../AGENTS.md).

## 9. Agent and workflow compliance

This guide is canonical. Every agent, skill or command that can create, edit, move or delete files must read it first. Plan-writers name exact paths and companions from it; implementers stop and surface a mismatch instead of inventing a rule; final reviewers check placement and path correctness.

Review mode for meta-maintenance changes is defined in [`AGENTS.md`](../AGENTS.md): changes run without a SPEC/PLAN and reports state `N/A — meta-maintenance change` for spec coverage and plan execution; GOAT audit diff mode is `N/A — no audit pack registered for repo.kind meta`. Rulebook changes are validated against [`goat-rulebook/AUTHORING.md`](../goat-rulebook/AUTHORING.md), [`goat-rulebook/README.md`](../goat-rulebook/README.md) and the schemas; template, docs and config changes are validated against the repository invariants and the consumer contract. Reviewers keep their read-only/no-gate boundary.

## Framework references

- [Rules](https://opencode.ai/docs/rules/)
- [Agents](https://opencode.ai/docs/agents/)
- [Config](https://opencode.ai/docs/config/)
- [Permissions](https://opencode.ai/docs/permissions/)
- [Skills](https://opencode.ai/docs/skills/)
- [Commands](https://opencode.ai/docs/commands/)

Definitions are verified against OpenCode v2.6.1 where cited.
