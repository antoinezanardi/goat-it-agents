# Canonical templates

This tree holds the canonical, placeholder-bearing definitions that adaptation copies and resolves into a repository's `.opencode/`, `opencode.json` and `AGENTS.md`. This repository's own harness is generated from it (dogfooding); see `docs/architecture.md` and `docs/adaptation.md` §7.

Layout:

```text
templates/
├── README.md          this file
├── opencode.json      managed-keys baseline for opencode.json
├── shared-rules.md    shared rules injected into AGENTS.md (§1–§9)
├── agents/            10 canonical agent templates, one file per agent ID
├── skills/            reserved (.gitkeep only)
└── commands/          reserved (.gitkeep only)
```

## Mapping

| Template | Generated into a repository |
| --- | --- |
| `templates/agents/<id>.md` | `.opencode/agents/<id>.md`, placeholders resolved, enabled agents only |
| `templates/skills/<id>/**` | `.opencode/skills/<id>/**` (Model 1: invariant `SKILL.md` + relevant stack references/assets) — reserved, empty until issue #4 |
| `templates/commands/<name>.md` | `.opencode/commands/<name>.md` — reserved, empty until issue #4 |
| `templates/opencode.json` | `opencode.json` managed keys, merged with repo-specific keys |
| `templates/shared-rules.md` | managed shared-rules block of `AGENTS.md` (between `<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->` and `<!-- goat-it-agents:managed:end -->`) |

`goat-rulebook/` is deliberately NOT under `templates/`: it is a source catalog composed through `registry.json` into `.opencode/goat-rulebook/`, not a 1:1 copy.

## Editing rules

- Templates are the only place canonical definitions are edited.
- Generated output (`.opencode/**`, the managed keys of `opencode.json`, the managed block of `AGENTS.md`) is never edited by hand; it is regenerated after a template change.
- Frontmatter `description` placeholders stay literal in templates.
- Templates contain no repository-specific facts and no self-profile fallbacks; placeholders are the only variation.
- Shared-rule section numbers `§1`–`§9` in `shared-rules.md` are cited by other files and must not be renumbered.

Change workflow:

1. Edit the template under `templates/`.
2. Regenerate the matching output (`.opencode/agents/<id>.md`, managed `opencode.json` keys or the managed `AGENTS.md` block) by resolving placeholders from `goat-it-agents.json`.
3. Review template and generated output together in the same change.

## Placeholders

`{{repo.description}}`, `{{repo.stack}}`, `{{repo.baseBranch}}`, `{{repo.slug}}`, `{{memory.wing}}`, `{{memory.rooms}}`, `{{qualityGate}}`, `{{skills.enabled}}`, resolved from the repository's `goat-it-agents.json`. The resolved values for this repository are in `docs/architecture.md`.

## Forbidden in this tree

- No `.opencode/` directory: OpenCode discovers agents, skills and commands in `.opencode` directories, so a nested one would register placeholder-bearing definitions as live ones.
- No file named `AGENTS.md` or `CLAUDE.md`: OpenCode auto-loads nested instruction files when files below them are read, which would inject placeholder-bearing rules into sessions. This is why the shared rules live in `shared-rules.md`.
- No `opencode.json` or `opencode.jsonc` in any subdirectory of `templates/` (the baseline `templates/opencode.json` is the only config file; OpenCode would load it only for sessions started inside `templates/`): they could be picked up as configuration instead of being treated as templates.
- Root `opencode.json` must not use an `instructions` glob matching `templates/`: it would load template content as instructions.

Sources: <https://opencode.ai/docs/rules/> and <https://opencode.ai/docs/agents/> (OpenCode V2). The exact nested-file matching rule is not verified, so both instruction file names are avoided.

## Validation

`scripts/templates/validate-agents-permissions.py` (profile script `validatePermissions`, part of the quality gate) validates `templates/agents/*.md` and `templates/opencode.json`. There is no template-to-harness sync check yet; this is an accepted risk until the adaptation prompt exists.

## Reserved

`templates/scripts/` intentionally does not exist: the canonical source location of `.opencode/scripts/*` (for example `publish-docs.sh`, `fetch-pr-review-threads.sh`) is decided with issue #4.
