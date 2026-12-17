# Separate canonical templates from the meta-repo harness (dogfooding) — Design

Date: 2026-12-17 · Repository: `antoinezanardi/goat-it-agents` (`repo.kind: meta`, base branch `main`)
Amended: 2026-12-17 — D10 (implementer file commands) added during implementation, by user decision.

## Issues

- Closes #15
- Refs #3
- Refs #4

## 1. Goal and non-goals

**Goal.** Move the canonical OpenCode/agent templates out of this repository's live harness into a dedicated `templates/` tree, then generate this repository's own `.opencode/agents/*`, root `opencode.json` and the shared-rules block of root `AGENTS.md` from those templates ("eat your own dog food"). The meta harness stops carrying literal `{{...}}` placeholders, `AGENTS.md` §12 fallbacks and the meta path mapping.

**Non-goals** (explicit; see also §10 accepted risks):

- No adaptation prompt, no render script, no lock file (`.opencode/goat-it-agents.lock.json`) and no template-to-harness sync validator. The harness is generated once, by hand, following a documented procedure; it is allowed to be imperfect.
- No authoring of canonical skills, commands or scripts (issue #4). Only their future location is reserved.
- No move or change of `goat-rulebook/`, no change of its composition rules and no generation of `.opencode/goat-rulebook/` for this repository.
- No renumbering of the shared rules (§1–§9) and no change of any agent permission rule, except the implementer file-command exception (D10).

## 2. Current state (evidence)

- `.opencode/agents/*.md` (10 files, 78–993 lines) are both the canonical templates and the live agents. They contain `{{repo.description}}`, `{{repo.stack}}`, `{{repo.baseBranch}}`, `{{repo.slug}}`, `{{memory.wing}}`, `{{memory.rooms}}`, `{{qualityGate}}`, `{{skills.enabled}}` (for example `.opencode/agents/orchestrator.md:2,696-701`) and consumer paths (`docs/architecture.md`, `.opencode/goat-rulebook/`, `.opencode/skills|commands|scripts`).
- `.opencode/` contains only `agents/`; `docs/` contains only `adaptation.md` (issues #3, #4).
- The only meta-specific text left in the agent templates is the "Unresolved placeholders (self-profile fallback)" paragraph at `.opencode/agents/git-operator.md:868`.
- Root `AGENTS.md` holds the shared rules §1–§10 (consumed by adapted repos), the repo-maintenance rules §11 and the meta mode §12 (`AGENTS.md:115-141`).
- Shared-rule section numbers are cited externally: `AGENTS.md` §1, §3, §4, §8, §9 (`goat-rulebook/shared/index.md:16,23,64`, `goat-rulebook/shared/triage.md:61,76`, `goat-rulebook/shared/audit/triage.md:40,93`, `docs/adaptation.md:71,85`, agent bodies such as `.opencode/agents/orchestrator.md:713`, and `AGENTS.md §8` comments in every agent frontmatter).
- `scripts/validate-permissions.py:22-25` reads `.opencode/agents`, root `opencode.json` and `scripts/permissions-fixtures.json`; `goat-it-agents.json:41-42,44-47` wires them into `validateRulebook` / `validatePermissions` and the `qualityGate`.
- Root `opencode.json` contains only managed keys (`model`, `small_model`, `default_agent`, `experimental`, `permissions`, `policies`) and no repo-specific keys.

## 3. Decisions taken during brainstorming

| # | Decision |
|---|---|
| D1 | Template tree is a visible `templates/` directory at the repository root (no `.opencode` dot-dir inside it). |
| D2 | Scope: structure + files that exist today. Skills, commands and scripts are not authored here (#4). |
| D3 | Root `AGENTS.md` = concrete meta project facts + a managed block copied from the shared-rules template + unnumbered meta sections. |
| D4 | Validation: only retarget the existing permission validator at `templates/`; no sync check, no lock file. |
| D5 | Generated harness keeps consumer-contract paths verbatim; this change adds a real `docs/architecture.md`. No path rewriting during generation. |
| D6 | `goat-rulebook/` stays at the repository root. |
| D7 | `templates/scripts/` does not exist. `skills/` and `commands/` are reserved with `.gitkeep`. |
| D8 | The permission validator and its fixtures move to `scripts/templates/` and the validator is renamed `validate-agents-permissions`. The profile script key `validatePermissions` is kept (avoids changing the resolved `{{qualityGate}}` value in every harness agent). |
| D9 | The shared-rules template is not named `AGENTS.md` (see §5, OpenCode nested-`AGENTS.md` auto-loading): it is `templates/shared-rules.md`. |
| D10 | Added during implementation (user decision, 2026-12-17): only the `implementer` gets `mkdir *`, `cp *`, `mv *` = allow and `rm *` = ask (`rmdir *` and all other denies unchanged; every other agent keeps all four denied), so implementers can relocate files. Pinned in the validator fixtures (`implementerExemptions`, `implementerAllowed`, `implementerAsked`); documented in `templates/shared-rules.md` §8 and `AGENTS.md`. Shell rules cannot scope paths to the repository and `external_directory` does not inspect the path arguments of these commands (verified against OpenCode v2.6.1; sources in `docs/architecture.md`); the user was shown this and explicitly accepted the risk on 2026-12-17. |

Approaches considered: (A) keep single files and grow the §12 fallbacks — rejected (issue #15); (B) `templates/` tree + one-off hand-generated harness — **chosen**; (C) `templates/` tree + deterministic render script — deferred to the adaptation prompt (couples this repo to adaptation tooling).

## 4. Design — template tree and mapping

```text
templates/
  README.md            # purpose, mapping table, edit rule, forbidden names
  shared-rules.md      # shared rules §1–§9 (numbering preserved), no H1, no markers, no placeholders
  opencode.json        # managed-keys baseline (today's root opencode.json, verbatim)
  agents/<id>.md       # the 10 agent templates, {{...}} kept literal
  skills/.gitkeep      # reserved for #4
  commands/.gitkeep    # reserved for #4
```

| Template | Generated into a repository (consumer or this one) |
|---|---|
| `templates/agents/<id>.md` | `.opencode/agents/<id>.md`, placeholders resolved, enabled agents only |
| `templates/skills/<id>/**` | `.opencode/skills/<id>/**` (Model 1) |
| `templates/commands/<name>.md` | `.opencode/commands/<name>.md` |
| `templates/opencode.json` | `opencode.json` managed keys, merged with repo-specific keys |
| `templates/shared-rules.md` | managed shared-rules block of `AGENTS.md` |
| `goat-rulebook/` (stays at root, composed via `registry.json`) | `.opencode/goat-rulebook/` (not generated for this repo) |

Rules (documented in `templates/README.md` and `docs/architecture.md`):

- Templates are the only place canonical definitions are edited. `.opencode/**`, root `opencode.json` and the managed block of `AGENTS.md` are generated output and are never edited by hand; a template change requires regenerating the affected output.
- `templates/` never contains a `.opencode/` directory, a file named `AGENTS.md` or `CLAUDE.md`, or an `opencode.json(c)` in any subdirectory (the baseline `templates/opencode.json` is the only config file) (see §8 OpenCode findings). The root `opencode.json` never uses an `instructions` glob that matches `templates/`.
- `templates/agents/<id>.md` is byte-identical to the current `.opencode/agents/<id>.md` except `git-operator.md`, from which the self-profile-fallback paragraph (`.opencode/agents/git-operator.md:868`) is removed. Frontmatter `description` placeholders stay literal.
- `templates/opencode.json` is byte-identical to the current root `opencode.json`.

## 5. Design — `AGENTS.md`

`templates/shared-rules.md` contains today's `## 1.` … `## 9.` sections (including `### Friction log (every agent)` inside §9) with these edits only:

- §1 preface (both paragraphs): neutral wording — "`antoinezanardi/goat-it-agents` is the canonical, public reference …" and "All shared definitions use **OpenCode V2 only** …" instead of "This repository …" / "All definitions in this repository …".
- §1 last bullet: the self-profile sentence now says it is "used to generate its own harness from `templates/`" instead of "so placeholder-driven tools can resolve central metadata before adaptation" (the §12 fallback it described is removed).
- §8: the bullet naming `scripts/validate-permissions.py` (`AGENTS.md:77`) and the "shared baseline lives in root `opencode.json`" bullet (`AGENTS.md:78`) are rephrased generically (the shared baseline lives in the upstream `templates/opencode.json` and in each repository's managed `opencode.json` keys); the validator wording moves to the maintenance section below.
- §8 (D10): the scanner-semantics bullet's final clause is updated (`rm` is denied except for the `implementer` file-command exception, where it is `ask`), and one new bullet "File-command exception (`implementer` only)" is added after the "Shell rules match raw command text" bullet.
- §10, §11, §12 and the file H1 are not part of the template.

Root `AGENTS.md` (generated, concrete, meta only), in order:

1. `# Goat It Agents — Project instructions (meta repository)` plus a purpose paragraph (central reference repository, OpenCode V2 only).
2. `## Project facts (meta repository)`: identity (`repo.kind: meta`, base branch `main`); layout (`templates/`, `goat-rulebook/`, `schemas/`, `docs/`, `scripts/`, `.opencode/` = generated); the "edit templates, regenerate the harness" rule; quality gate (`validateRulebook`, `validatePermissions`); MemPalace wing `wing_project_goat_it_agents` and rooms; review mode (maintenance changes run without SPEC/PLAN, reports state `N/A — meta-maintenance change`, GOAT audit diff mode `N/A — no audit pack registered for repo.kind meta`, rulebook changes validated against `goat-rulebook/AUTHORING.md`, `goat-rulebook/README.md` and schemas); known gaps (no `.opencode/goat-rulebook/` here — the source is root `goat-rulebook/`; skills/commands/scripts pending #4).
3. The managed block, verbatim from `templates/shared-rules.md`:
   `<!-- goat-it-agents:managed:start source=templates/shared-rules.md -->` … `<!-- goat-it-agents:managed:end -->`.
4. Unnumbered sections (so they never collide with the cited `§` numbers): `## Adaptation and definitions (central)` (today's §10) and `## Maintaining this repository` (today's §11 plus the validator description moved out of §8, with the new script path).
5. §12 (meta mode, placeholder fallback, path mapping) is deleted; its still-valid facts live in item 2.

## 6. Design — generation procedure, validators and docs

**Generation procedure (one-off, manual; documented in `docs/adaptation.md` §7).** For every agent in `agents.enabled` of `goat-it-agents.json`: take `templates/agents/<id>.md` and resolve the 8 placeholders from the self-profile with no other change; rewrite `.opencode/agents/<id>.md` in place. Regenerate root `opencode.json` (managed keys from `templates/opencode.json` + repo-specific keys, none today) and the managed block of `AGENTS.md`.

| Placeholder | Resolved value for this repository |
|---|---|
| `{{repo.description}}` | `Canonical Goat It agents, skills, commands, Goat Rulebook and adaptation reference repository.` |
| `{{repo.stack}}` | `Markdown/YAML/JSON · OpenCode V2` |
| `{{repo.baseBranch}}` | `main` |
| `{{repo.slug}}` | `goat-it-agents` |
| `{{memory.wing}}` | `wing_project_goat_it_agents` |
| `{{memory.rooms}}` | `architecture, workflow, decisions, docs, packs` |
| `{{qualityGate}}` | `validateRulebook, validatePermissions` |
| `{{skills.enabled}}` | `brainstorming, context7, goat-audit, receiving-code-review, report-agent-issue, writing-plans` |

**Sequencing (live sessions load `.opencode/agents/`; it must never be empty or missing an agent mid-change).** (1) capture the validator baseline (agent and rule counts) before any edit; (2) create `templates/` from the current files (copy, then apply the §4 edits); (3) rewrite `.opencode/agents/*`, root `opencode.json` and the `AGENTS.md` block in place from the templates; (4) move/rename the validator and fixtures and retarget them; (5) update `goat-it-agents.json`, schema description and docs.

**Validator relocation.**

- `scripts/validate-permissions.py` → `scripts/templates/validate-agents-permissions.py` and `scripts/permissions-fixtures.json` → `scripts/templates/permissions-fixtures.json` (both moved with plain `mv`; git records delete + add and detects the rename by content similarity at commit time).
- Path constants: `ROOT` stays the repository root (three `.parent` hops from the relocated file instead of two); `AGENTS_DIR = ROOT / "templates" / "agents"`; `OPENCODE_CONFIG = ROOT / "templates" / "opencode.json"`; `FIXTURES = ROOT / "scripts" / "templates" / "permissions-fixtures.json"`. Docstring and messages state that the canonical templates are validated.
- Fixture strings that embed the old script/fixture path (`scripts/permissions-fixtures.json:5,57,58,189`) are updated to the new path; their semantics (the command must stay `ask`/never-allowed) do not change.
- The validator checks the same rule set as today; expected result is identical agent count (10 agents, 9 shell-capable) and identical total rule count to the captured baseline.
- `goat-it-agents.json`: `validateRulebook` keeps its `jq empty` list with the fixtures path updated to `scripts/templates/permissions-fixtures.json`; `validatePermissions` becomes `python3 scripts/templates/validate-agents-permissions.py`. Script keys and `qualityGate` order are unchanged.
- No validator is added for the generated harness (D4).
- Validator fixtures/logic for D10: new fixture keys `implementerExemptions`, `implementerAllowed`, `implementerAsked`; the never-allowed and denied loops skip commands listed in `implementerExemptions` for the `implementer` agent only; `deniedSubcommands` gains `mkdir -p tmp/dir`, `mv a b` and `cp a b`; the implementer-specific checks assert allow/ask; expected total result unchanged (9 agents, 2011 rules).

**Docs.**

- New `docs/architecture.md` (the file the generated agents tell themselves to read): repository layout and responsibilities, template↔harness mapping (§4), the placeholder table (moved from `docs/adaptation.md` §7), the edit rule and forbidden names in `templates/`, the managed-block rule for `AGENTS.md`, validators, and known gaps.
- `docs/adaptation.md`: §3 step 1 and step 4 name `templates/` as the adaptation input (never copy from the reference's own `.opencode/`, which is this repository's resolved harness); §4 names `templates/opencode.json` as the managed baseline; §7 is rewritten as "Dogfooding: generating this repository's harness" (procedure above, no fallbacks, no path mapping, review mode pointing at the root `AGENTS.md` project facts).
- `schemas/repo-profile.schema.json`: only the `meta` description in `repo.kind` changes to "self-profile used to generate the central repository's own harness from `templates/`".

## 7. Files to create, modify, delete and migration impact

Create:

- `templates/README.md`, `templates/shared-rules.md`, `templates/opencode.json`
- `templates/agents/{brainstormer,docs-fetcher,final-reviewer,gatekeeper,git-operator,goat-auditor,implementer,orchestrator,plan-writer,receiving-code-review}.md`
- `templates/skills/.gitkeep`, `templates/commands/.gitkeep`
- `docs/architecture.md`

Move (plain `mv`) and edit:

- `scripts/validate-permissions.py` → `scripts/templates/validate-agents-permissions.py`
- `scripts/permissions-fixtures.json` → `scripts/templates/permissions-fixtures.json`

Modify:

- `templates/agents/implementer.md` and `.opencode/agents/implementer.md` (four rule effects: `rm` ask; `mv`, `cp`, `mkdir` allow; D10), plus one added "Do not" item (7) restating the D10 limits (review point P7)
- `.opencode/agents/*.md` (10 files, regenerated with resolved placeholders)
- `opencode.json` (regenerated; content identical to today)
- `AGENTS.md` (restructured per §5)
- `docs/adaptation.md`, `goat-it-agents.json`, `schemas/repo-profile.schema.json`

Delete: none beyond the two moves. Note: `scripts/validate-permissions.py` / `scripts/permissions-fixtures.json` were moved with plain `mv` (git records delete + add; the rename is detected by similarity).

Migration impact:

- **Consumer adaptation.** The canonical agent definitions move from `.opencode/agents/` to `templates/agents/` in the reference. The adaptation prompt (not implemented yet) and any consumer-side instruction that reads the reference must read `templates/`; reading the reference's `.opencode/agents/` would copy this repository's resolved values. `docs/adaptation.md` states this.
- **External `AGENTS.md` § citations** (§1, §3, §4, §8, §9) remain valid: numbering and headings are preserved inside the managed block.
- **Quality gate.** Gate order and keys are unchanged; only the script paths change.

## 8. Stack requirements and sources (OpenCode V2)

Fetched through `docs-fetcher` (webfetch fallback; Context7 quota exhausted, issue #12); verified against OpenCode `v2.6.1` (latest on 2026-12-17; the exact docs build is ⚠️ UNVERIFIED because docs pages show no version label):

- Agents are discovered only inside `.opencode` (and global config) directories as `{agent,agents}/**/*.md`; discovery walks up from the cwd and never down, so a root `templates/agents/*.md` is never registered. A nested `templates/.opencode/` would be discovered only if a session's cwd were inside `templates/`. Sources: <https://opencode.ai/docs/agents/>, <https://raw.githubusercontent.com/anomalyco/opencode/v2.6.1/packages/core/src/config/discovery.ts>, <https://raw.githubusercontent.com/anomalyco/opencode/v2.6.1/packages/core/src/config/plugin/agent.ts>.
- Nested `AGENTS.md` (and `CLAUDE.md`) files below the workspace are auto-loaded when a file or directory under them is read ("Instruction files below the workspace are discovered as the agent explores the project"). A `templates/AGENTS.md` would therefore inject placeholder-bearing rules into context — hence D9. Source: <https://opencode.ai/docs/rules/>. ⚠️ UNVERIFIED: the exact matching rule (exact file name, case, whether `grep`/`glob` alone triggers the load); the design avoids both names so it does not depend on it.
- `opencode.json` is discovered only as a direct child of the cwd or ancestors (and `.opencode/opencode.json`); `templates/opencode.json` is not loaded. The `instructions` key accepts globs, so no broad glob may match `templates/`. Source: <https://opencode.ai/docs/config/>, <https://raw.githubusercontent.com/anomalyco/opencode/v2.6.1/packages/core/src/config.ts>.
- Skills and commands are discovered only under `.opencode`/`.claude`/`.agents` (and global) directories; `templates/skills/` and `templates/commands/` are not registered. Sources: <https://opencode.ai/docs/skills/>, <https://opencode.ai/docs/commands/>. ⚠️ UNVERIFIED at source level for V2 command discovery (docs only).
- V2 agent frontmatter and config use plural `permissions` arrays of `{action, resource, effect}`, last match wins, default `ask`. Source: <https://opencode.ai/docs/permissions/>, <https://opencode.ai/docs/migrate-v1/>. Cite V2 paths explicitly: `opencode.ai/docs/en/...` serves V1 docs.
- Shell `external_directory` inference: only `cd`-family commands and the shell `workdir` produce directories; `mkdir`/`cp`/`mv`/`rm`/`touch`/redirect path arguments are not inspected; V2 has no documented path-scoped shell permission. Sources: https://opencode.ai/docs/permissions ("Directories"), `packages/core/src/shell/parse.ts:12,212-217` and `packages/core/test/shell-parse.test.ts` at tag v2.6.1 (verified through docs-fetcher; the cumulative-cwd behavior of `cd` chains is source-read only, ⚠️ UNVERIFIED at runtime).

## 9. GOAT constraints

No Goat Audit pack is registered for `repo.kind: meta`, so audit-check IDs do not apply (stated as `N/A — no audit pack registered for repo.kind meta`). The design is instead bound by these repository invariants:

| Constraint (source) | Design decision |
|---|---|
| V2-only definitions (current `AGENTS.md` preface) | Templates keep V2 `permissions` arrays; `validate-agents-permissions` runs against `templates/agents/` and passes. |
| Safety and secrets baseline (`AGENTS.md` §2) and shared permission baseline (§8) | Permission frontmatter and `opencode.json` `permissions`/`policies` move byte-identically; no rule is added, removed or reordered. Verified by diff and by validator counts equal to the pre-change baseline. Exception: the four implementer file-command rules (D10) are the only permission-rule changes. |
| Mutations only through `git-operator` (§3) | Unchanged; this change adds no new mutation path. Publishing the spec and commits go through `git-operator`. |
| Stable `AGENTS.md` § citations (§1, §3, §4, §8, §9) | `templates/shared-rules.md` keeps headings and numbering; meta sections are unnumbered. |
| Placeholder vocabulary (`docs/adaptation.md` §7) | Templates keep exactly the 8 existing placeholders; harness files contain none. |
| Strict schemas (`schemas/*.json`, `AGENTS.md` §11) | The only schema edit is a `description` string; `jq empty` (gate `validateRulebook`) must still pass. |
| Rulebook authoring standard (`goat-rulebook/AUTHORING.md`, README) | `goat-rulebook/` is untouched. |
| OpenCode discovery behavior (§8 above) | No `templates/.opencode/`, no `templates/AGENTS.md` / `CLAUDE.md`, no `instructions` glob matching `templates/`. |

## 10. Constraints accepted as risks

| Risk | Reason | Revisit when |
|---|---|---|
| Harness permissions and bodies are not validated against templates (D4); drift is possible after a template edit. | User decision: the adaptation prompt does not exist, so byte or hash comparison is not realistic. | The adaptation prompt introduces lock-file hashes or a harness validator. |
| Harness agents reference `.opencode/goat-rulebook/`, `.opencode/skills|commands|scripts` and docs that this repo does not provide (except `docs/architecture.md`, added here). | D5 keeps paths verbatim; skills/commands/scripts are #4; rulebook generation for `meta` is not designed. | #4 lands and a `meta` rulebook generation exists. |
| `.opencode/scripts/publish-docs.sh` and `fetch-pr-review-threads.sh` have no canonical source location (`templates/scripts/` was dropped, D7). | User decision; the source location is decided with the scripts themselves. | #4 is designed. |
| Templates, harness and the `AGENTS.md` block duplicate content (≈7,000 lines of agent text twice). | Inherent to dogfooding without a build step. | Deterministic regeneration exists. |
| Resolved descriptions read awkwardly (for example "for the Canonical … repository. project (…)"). | The profile `repo.description` is a full sentence, no tailoring is performed. | The adaptation prompt tailors descriptions. |
| No `.opencode/goat-it-agents.lock.json` for this repository. | Lock file is produced by the adaptation prompt. | The adaptation prompt exists. |
| Hand-generating 10 agent files can introduce typos in resolved values. | Mitigated by task-level checks (no literal `{{`; template-vs-harness diff shows placeholder lines only). | Same as drift risk above. |
| Implementer `mkdir`/`cp`/`mv` allow and `rm` ask are not path-scoped: shell rules match raw command text, so they also match paths outside the repository; `external_directory` does not inspect their path arguments (verified, OpenCode v2.6.1). | User decision (D10), taken after the verified finding above, risk explicitly accepted 2026-12-17; `rm` stays `ask`; instructions forbid paths outside the repository, `.git/`, `.env*` and files outside task ownership. | OpenCode offers path-scoped shell permissions, or starts inspecting the path arguments of `mkdir`/`cp`/`mv`/`rm`. |

## 11. Verification scenarios and test coverage

The repository has no application code or unit/acceptance test suite; its quality gate is `validateRulebook` (`jq empty` on JSON files) and `validatePermissions`. Every code or data change in this design is covered by the gate or by the checks below (executed as task-level checks, not new permanent tests).

Scenarios (names and scope; the plan writes the exact commands):

1. **Templates equal today's definitions.** Each `templates/agents/<id>.md` equals the pre-change `.opencode/agents/<id>.md`, except the removed `git-operator.md` paragraph; `templates/opencode.json` equals the pre-change `opencode.json`.
2. **Harness is resolved.** No `{{` remains in `.opencode/agents/*.md`; diff template vs harness shows only placeholder-bearing lines; the harness agent set equals `agents.enabled`.
3. **Permission rules unchanged except D10.** The frontmatter `permissions` blocks of every harness agent equal those of its template; template permissions equal the pre-change baseline except the four implementer rules (D10); validator agent and rule counts equal the captured baseline (9 agents, 2011 rules).
4. **Gate passes.** `validateRulebook` and `validatePermissions` pass with the relocated validator and fixtures.
5. **AGENTS.md block equals the template.** The text between the managed markers is identical to `templates/shared-rules.md`; headings `## 1.`–`## 9.` are present; §12 and its placeholder/path-mapping text are gone; no remaining reference to `AGENTS.md` §12 in the repository.
6. **Docs consistency.** No document still describes `.opencode/agents/*.md` as the canonical templates or `scripts/validate-permissions.py` as the validator path; `docs/architecture.md` exists and its mapping table equals §4.
7. **Forbidden names.** `templates/` contains no `.opencode/`, `AGENTS.md` or `CLAUDE.md`; root `opencode.json` has no `instructions` key.
8. **Secrets.** No `.env*` content is read, created or published.
9. **D10 pinned.** The validator asserts implementer `mkdir`/`cp`/`mv` = allow and `rm` = ask, and every other agent still denies all four.

Mutation testing: not applicable (not part of the profile `qualityGate`).

## 12. Out of scope

Adaptation prompt and lock file; template-to-harness sync validator; authoring skills, commands and scripts (#4); moving or recomposing `goat-rulebook/`; generating `.opencode/goat-rulebook/` for this repository; renumbering or rewording shared rules beyond the §5 edits listed above; migrating existing consumer repositories (their next adaptation reads `templates/`).
