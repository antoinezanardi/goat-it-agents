# Shared audit modules — design contract (issue #29)

Closes #29. Refs #24, #26, #27, #28.

## Goal

Every check is defined once. API and web-game packs, and later infra, web-admin and meta packs, reuse shared checks. No plan document.

Delivery: three stacked PRs, each under 100 files (CodeRabbit review limit) and each passing the quality gate: (1) tooling, schemas and contract docs; (2) SEC, SUP, CICD, PLAT migration; (3) all remaining categories. Only the third closes #29.

## Settled decisions

1. Shared checks are organised in **topic modules**; each pack chooses its modules.
2. Merged checks that disagree: **strictest wins** (higher severity, Core if either had it, one ID).
3. Where one side is stricter or split finer, the **stricter version is adopted** as shared.
4. **Generic checks that only one pack has** also move into modules.
5. Modules hold **no repository paths**; each pack supplies `Look` globs and decision docs.
6. A consumer amends **one check**, not a whole category file.
7. #29 ships a **small composition and verification script**.
8. #29 lands **before** #26, #27, #28.

These override the issue's "no added checks, no severity/Core change, no tooling" scope. "Reach" no longer exists.

## Layout

```text
goat-rulebook/shared/audit/modules/<module>/<code>.md    # <code> = lowercase category code
goat-rulebook/packs/<slug>/audit/references/*.md         # category header + pack-only checks
goat-rulebook/packs/<slug>/audit/pointers.json           # per-check Look globs and decision docs
scripts/rulebook/compose.py                              # stdlib only
```

## Modules

| Module | Applies to every repository that |
|---|---|
| `core` | exists (any kind) |
| `github` | is hosted on GitHub (repository settings, rulesets, security features) |
| `ci-cd` | builds and releases through GitHub Actions |
| `node-pnpm` | uses Node.js with pnpm |
| `typescript` | has TypeScript source |
| `container-image` | ships a container image |
| `http-server` | serves HTTP |
| `nuxt` | is built with Nuxt (includes Vue) |
| `web-ui` | renders a browser user interface |
| `a11y` | has a user interface that must be accessible |
| `web-i18n` | renders a browser UI and localises it |
| `i18n` | localises user-facing content |
| `testing` | has automated unit and acceptance tests in Node.js (Vitest, Cucumber, Playwright when used) |
| `zod` | validates data with Zod |
| `sentry` | reports errors to Sentry |
| `scripts` | keeps maintained automation scripts in a root `scripts/` folder, in any language |
| `docs` | maintains human documentation |
| `agent-tooling` | is developed with AI agents |

Approved by the maintainer. Every module has a one-line applicability rule in `goat-rulebook/README.md`. NestJS, MongoDB, PWA and SEO checks stay in packs (single user each). A check conditional on an optional tool inside a module (for example Playwright) stays in the pack.

**Placement rule:** a check belongs in a module only if it applies to every repository using that module. Otherwise it stays in the pack. A check lives in exactly one place. A module is used by a pack that does not yet meet its rule only if the rule is genuinely true for that repository.

## Module file format

```markdown
# <CODE> — <module> module

## <Section title>

- **[<CODE>-<SLUG>] Title** — criterion.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], project: @decision

## Sources

[1] ...
```

- No `Look`. No literal repository path in criterion or `Src`.
- `project: @decision` is present when the check relies on a repository decision.
- Source numbers are local to the file.

## Manifest and pointers (schemaVersion 2)

- `manifest.json` gains `audit.modules` (ordered, unique, required, may be empty).
- A module fragment is included for a category when its code equals a pack category code. A fragment of a used module whose code has no pack category is a validation error unless listed in `audit.moduleExclusions` (`{ "<module>": ["<CODE>"] }`), so nothing is dropped silently. `core` and `docs` use only category codes common to every kind.
- `pointers.json` (strict schema `schemas/goat-rulebook-pointers.schema.json`): `{ "schemaVersion": 1, "checks": { "<CHECK-ID>": { "look": ["glob"], "projectDocs": ["path.md §x"], "references": ["path §x"], "verified": ["library x.y"] } } }`. Only IDs of shared checks included in the pack are allowed. `projectDocs` defaults to the category's first `decisionDocs` entry; `references` adds non-decision `project:` sources; `verified` adds pack-only version tags.
- A decision doc cited by a shared check is added to the category's `decisionDocs` when it differs from the listed ones, and obeys the AUTHORING §5 existence-or-tracked rule.

## Composition

For each category, in order:

1. Heading and scope prose from the pack reference file.
2. Module sections in `audit.modules` order, then pack sections. Same-titled sections are merged (module checks first). Sections are renumbered and `## Contents` regenerated.
3. `Look` from pointers is inserted before `Src`; `@decision` is replaced by the resolved docs.
4. `## Sources` are merged, deduplicated by URL (latest fetch date wins) and renumbered; every `[n]` is rewritten.
5. Output is deterministic.

## Overlay (schemaVersion 2)

- New `replace-check` (`checkId`, `source` holding exactly one check) and `remove-check` (`checkId`, `description` required). They apply to composed references; unknown IDs fail.
- `replace` on `audit/references/*.md` is forbidden. `append` stays.
- Removed IDs stay retired (decision note keeps the slug marked `(removed)`).

## Merge rules

- Stable ID: keep an existing slug when it is stack-neutral; otherwise allocate a neutral one.
- Severity: highest. Core: true if any side had it. Evidence/Diff: the method that verifies the adopted criterion.
- Values that differ (limits, windows, levels) move to decision docs ("the documented …").
- Conflicting demands are worded "follows the documented policy" when still meaningful, else each stays pack-specific. Known cases: validation error details, CORS, final image contents, release back-merge, SLO deferral, page-size limits, retry policy, console use, unsupported locale, unknown fields, enum ban, versions in prose.
- Criteria follow AUTHORING CR1–CR10.
- Fix on the way: API internal duplicates (action SHA pinning, code scanning, health no-store), API pagination conflict, web-game release back-merge vs ruleset conflict.

## Proof: migration map

`docs/specs/2026-12-22-shared-audit-modules-migration.tsv` has one row per pre-change check of each pack: `pack, old_id, outcome (kept|moved|merged|renamed|split), new_id(s), module|pack, old severity, new severity, old core, new core`. No old check is dropped without a row naming its successor. New obligations per pack (checks gained) are listed by the script.

`compose.py` commands: `verify` (all packs: attribute format, unique IDs per composed pack, resolved sources, no unused source, pointers valid, modules free of paths and `Look`), `compose --pack <slug> --out <dir>`, `compare --baseline <git-ref> --map <tsv>` (every old ID accounted for, no severity or Core downgrade).

## Counts and Core ratio

Hand-written check and Core counts are removed from manifests and pack prose; the script reports them. Every Core mark is kept; the AUTHORING §7 ceiling for migrated packs is reset to the measured result.

## Companion changes

- `schemas/`: pack manifest v2, overlay v2, new pointers schema.
- `goat-rulebook/README.md` §1–§6, `AUTHORING.md` §2, §4, §5, §7, §8, §9.
- `goat-rulebook/shared/index.md`, `shared/audit/{index,triage}.md`, `shared/audit/templates/triage-templates.md`: overlay wording.
- `goat-it-agents.json`: `validateRulebook` also checks the pointers files and schema and runs `compose.py verify`.
- `docs/architecture.md` §2 and §6; `AGENTS.md` quality gate text.

## Out of scope

Authoring infra, web-admin or meta packs; consumer repository changes; the adaptation engine (#34) and full semantic validator (#33), which reuse `compose.py` parsing.
