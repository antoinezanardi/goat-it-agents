# Goat Rulebook — central source catalog

This directory is the canonical source of the **Goat Rulebook** for Goat It repositories. Consuming repositories never read it directly: adaptation resolves their repository profile through `registry.json`, composes the selected layers into fixed managed files under `.opencode/goat-rulebook/`.

## Table of Contents

- [Audience](#audience)
- [Related guides](#related-guides)
- [1. Ownership and layers](#1-ownership-and-layers)
- [2. Source layout](#2-source-layout)
- [3. Fixed resolved layout](#3-fixed-resolved-layout)
- [4. Resolution and composition](#4-resolution-and-composition)
- [5. Consumer overlay contract](#5-consumer-overlay-contract)
- [6. Validation rules](#6-validation-rules)
- [7. Maintaining packs and checklists](#7-maintaining-packs-and-checklists)

## Audience

Rulebook maintainers, auditors and agents.

## Related guides

- [`AUTHORING.md`](AUTHORING.md) — Goat Audit pack authoring standard.
- [`docs/architecture.md`](../docs/architecture.md) — repository layout, template↔harness mapping, placeholders, rules and harness regeneration.
- [`templates/README.md`](../templates/README.md) — template tree layout, mapping, editing rules, placeholders and forbidden contents.
- [`AGENTS.md`](../AGENTS.md) — project instructions, shared rules and quality gate.

## 1. Ownership and layers

| Layer | Central / consumer path | Owner | Purpose |
|---|---|---|---|
| Shared | `goat-rulebook/shared/` | `antoinezanardi/goat-it-agents` | Universal rulebook files: index, review, gates, unit/acceptance-test contract, triage, audit core and templates. |
| Audit module | `goat-rulebook/shared/audit/modules/<module>/` | `antoinezanardi/goat-it-agents` | Shared audit checks organised by topic; each audit pack chooses its modules. |
| Family | `goat-rulebook/families/<family>/` | `antoinezanardi/goat-it-agents` | Generic stack defaults for `api`, `web` and `infra` repositories, plus optional shared audit reference layers. Repository docs stay authoritative for project facts. |
| Audit pack | `goat-rulebook/packs/<slug>/` | `antoinezanardi/goat-it-agents` | **Goat Audit pack only**: audit manifest, category headers and pack-only checks, per-check pointers, decision-doc/trigger metadata, evidence/triage additions and audit templates. |
| Consumer overlay | `goat-rulebook/` at the consuming repository root | Consuming repository | Repository-specific non-audit rulebook content (gate relevance rules, unit/acceptance-test checklists, ignored paths) and repository-specific audit checklist amendments. |

- Every check is defined in exactly one place: a shared module or one pack.
- Shared, family, module and audit-pack changes are reworked upstream in `antoinezanardi/goat-it-agents`.
- The consumer overlay is the only writable rulebook source in a consuming repository. It is applied through the normal repository change cycle.
- Non-audit central packs are intentionally not supported: project facts and repo-specific rules belong in the consuming repository's docs and overlay, never duplicated in a central pack.
- `.opencode/goat-rulebook/**` is managed, read-only output and must never be edited manually.

## 2. Source layout

```text
goat-rulebook/
  README.md
  AUTHORING.md                      # strict pack/check authoring standard (central-only)
  registry.json
  shared/
    index.md review.md gates.md triage.md
    audit/
      index.md evidence.md triage.md
      unit-tests.md acceptance-tests.md
      templates/full-audit-report.md triage-templates.md
      modules/<module>/<code>.md    # shared checks; <code> = lowercase category code
  families/<family>/
    review.md gates.md ...          # generic stack defaults (optional per file)
    audit/...                       # optional shared audit layers/references
  packs/<slug>/                     # Goat Audit pack only
    manifest.json
    audit/index.md evidence.md triage.md
    audit/references/*.md           # category header, scope prose and pack-only checks
    audit/pointers.json             # per shared check: Look globs and decision docs
    audit/templates/*.md            # optional additions/overrides
```

Schemas:

- `schemas/goat-rulebook-registry.schema.json` — `registry.json`.
- `schemas/goat-rulebook-pack.schema.json` — every `packs/<slug>/manifest.json` (audit outputs only).
- `schemas/goat-rulebook-pointers.schema.json` — every `packs/<slug>/audit/pointers.json`.
- `schemas/goat-rulebook-overlay.schema.json` — consuming repository `goat-rulebook/overlay.json`.

### Audit modules

A pack lists the modules it uses in `audit.modules`. Each module has one applicability rule:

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
| `testing` | has automated tests in any language (unit and/or acceptance; Vitest, Cucumber, Playwright, Python unittest and shell suites when used) |
| `zod` | validates data with Zod |
| `sentry` | reports errors to Sentry |
| `scripts` | keeps maintained automation scripts in a root `scripts/` folder, in any language |
| `docs` | maintains human documentation |
| `agent-tooling` | is developed with AI agents |
| `broker` | deploys through the Goat It central deployment broker |
| `sonarcloud` | analyzes code with SonarCloud |

NestJS, MongoDB, PWA and SEO checks stay in packs (single user each), as does a check conditional on an optional tool inside a module (for example Playwright).

`agent-tooling` means OpenCode-based agent tooling: every Goat It repository uses OpenCode V2, and its checks assume OpenCode agents, skills, commands, permissions and configuration.

The `a11y` module requires WCAG 2.2 level AAA for every user interface.

**Placement rule:** a check belongs in a module only if it applies to every repository using that module; otherwise it stays in the pack. A pack uses a module whose rule it does not yet meet only if the rule is genuinely true for that repository.

A module file holds only its title, sections, checks and sources:

```markdown
# <CODE> — <module> module

## <Section title>

- **[<CODE>-<SLUG>] Title** — criterion.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], project: @decision

## Sources

[1] ...
```

- No `Look` and no literal repository path in a criterion or `Src` (the `scripts` module may name the root `scripts/` folder, which is its applicability rule).
- `project: @decision` is present when the check relies on a repository decision.
- Source numbers are local to the file.
- Bracketed digits `[n]` in prose, check titles and criteria are source citations (never markdown link text, inline code indices or requirement IDs).
- `core` and `docs` use only category codes common to every pack.

### Pointers

`audit/pointers.json` is `{ "schemaVersion": 1, "checks": { "<CHECK-ID>": { "look": ["glob"], "projectDocs": ["path.md §x"], "references": ["path §x"], "verified": ["library x.y"] } } }`. Only IDs of shared checks included in the pack are allowed. Every key is optional:

- `projectDocs` defaults to the category's first `decisionDocs` entry; every listed doc (ignoring its optional `§` section) must be in the category's `decisionDocs`;
- `references` adds further `project:` sources that are not decision documents;
- `verified` appends a `(verified: …)` tag for library behaviour that holds for that pack only.

### Composition script

`python3 scripts/rulebook/compose_audit_packs.py [--root <dir>] <command>` (stdlib only):

| Command | Result |
|---|---|
| `verify` | Verifies modules and every pack (attribute format, unique IDs, sources, pointers, module purity) and prints check and Core totals. |
| `compose --pack <slug> --out <dir>` | Writes the composed category references of one pack. |
| `inventory --pack <slug>` | Prints the composed checks and totals of one pack as JSON. |
| `compare --baseline <git-ref> --map <tsv>` | Verifies a check migration against a baseline and lists the checks gained per pack. |

The `compare` map is tab-separated with header `pack`, `old_id`, `outcome` (`kept`, `moved`, `merged`, `renamed`, `split`), `new_ids`, `location` (module name or `pack`), `old_severity`, `new_severity`, `old_core`, `new_core` (`✓` or empty). Comma-separate multiple successors. A row may be omitted only for a check whose ID and location are unchanged.

## 3. Fixed resolved layout

Every consuming repository materializes the same managed layout under `.opencode/goat-rulebook/`:

```text
index.md
review.md
gates.md
triage.md
audit/
  index.md
  evidence.md
  triage.md
  unit-tests.md
  acceptance-tests.md
  references/*.md
  templates/*.md
```

Required fixed outputs are the four root markdown files (`index.md`, `review.md`, `gates.md`, `triage.md`) and `audit/index.md`, `audit/evidence.md`, `audit/triage.md`, `audit/unit-tests.md`, `audit/acceptance-tests.md`, `audit/templates/full-audit-report.md`, `audit/templates/triage-templates.md`. Audit packs may declare additional templates under `audit/templates/`. Test-convention files under `audit/` are normative audit checklists distinct from the consuming repository's convention guides in `docs/`.

## 4. Resolution and composition

1. Read the consuming repository profile `goat-it-agents.json` (`repo.slug`, `repo.kind`).
2. Look up `repo.slug` in `registry.json`; validate `repo.kind` matches the registry entry `kind`.
3. Validate `families.<family>.path` exists and the audit pack manifest at `<entry.pack>/manifest.json`; validate manifest `slug`, `kind` and `family` match the registry entry.
4. **Non-audit files** (`index.md`, `review.md`, `gates.md`, `triage.md`, `audit/unit-tests.md`, `audit/acceptance-tests.md`): compose `shared/<target>` then, when present, `families/<family>/<target>`. Packs never contribute to these files; repository-specific test checklists are appended from the consumer overlay and point to the repository's docs for convention details.
5. **Audit files**: for each required target in `manifest.files`, compose its `layers` in declared order. Layers must be ordered shared first, then optional family layer (`families/<family>/...`), then pack layer (`packs/<slug>/...`). Join layers with a blank line (`\n\n`).
6. Validate every required fixed output target is present and every source file exists.
7. Compose each `manifest.audit.categories[]` entry into `audit/references/<basename of reference>`; duplicate output basenames are invalid. A module fragment is included when its code equals the category code. A fragment of a used module whose code has no pack category is an error unless listed in `audit.moduleExclusions` (`{ "<module>": ["<CODE>"] }`), so nothing is dropped silently. For each category:
   1. take the heading and scope prose from the pack reference file;
   2. add module sections in `audit.modules` order, then pack sections; merge same-titled sections (module checks first), renumber sections and regenerate `## Contents`;
   3. insert `Look` from the pointers before `Src` and replace `@decision` with the resolved docs;
   4. merge `## Sources`, deduplicated by URL (latest fetch date wins), renumber them and rewrite every `[n]`.
8. Apply the consumer overlay operations in declaration order (see §5). An overlay that replaces or appends to `audit/index.md` must leave exactly one `{{AUDIT_CATEGORY_INDEX}}` marker in the resulting content; validation fails otherwise.
9. Generate the audit category index table from `manifest.audit.categories` plus the counts parsed from the final post-overlay reference files, and replace the `{{AUDIT_CATEGORY_INDEX}}` marker in the final composed `audit/index.md` with that table and its totals line. No unresolved marker may remain.
10. Prepend the generated **Resolved pack** block to the composed `index.md` (using the final overlay operation count):
   `> **Resolved pack** — repository \`<slug>\` · kind \`<kind>\` · family \`<family>\` · audit pack \`<pack>\` · upstream \`antoinezanardi/goat-it-agents@<commit>\` · overlay \`goat-rulebook/overlay.json\` (<n> operation(s)) · managed read-only.`
11. Validate the composed result (§6) and write the managed files.

Composition is deterministic: the same upstream commit, pack manifest, profile and overlay must produce byte-identical managed files.

## 5. Consumer overlay contract

A consuming repository may commit a `goat-rulebook/` directory at its root:

```text
goat-rulebook/
  overlay.json
  ...markdown sources referenced by overlay.json
```

`overlay.json`:

```json
{
  "$schema": "https://raw.githubusercontent.com/antoinezanardi/goat-it-agents/main/schemas/goat-rulebook-overlay.schema.json",
  "schemaVersion": 2,
  "operations": [
    {
      "op": "append",
      "target": "gates.md",
      "source": "fragments/gates-relevance.md",
      "description": "Repository-specific gate relevance rules"
    },
    {
      "op": "replace-check",
      "checkId": "SEC-PRODUCTION-API-DOCS-PUBLIC-ACCESS-RESTRICTION",
      "source": "checks/sec-production-api-docs.md",
      "description": "Accepted risk amendment"
    },
    {
      "op": "remove-check",
      "checkId": "SEC-HSTS-HTTPS-SCOPE-REVIEW",
      "description": "Not applicable: TLS terminates outside this repository"
    }
  ]
}
```

- `append` appends the source fragment after the composed target content, separated by a blank line.
- `replace` replaces the composed target content entirely with the source file.
- `replace-check` replaces one composed check; `source` holds exactly one check (title and attribute lines) with the same ID, whose `Src` cites only `project:` paths or sources already listed in that reference.
- `remove-check` removes one composed check; `description` is required and the ID stays retired (its decision note keeps the slug marked `(removed)`).
- `replace-check` and `remove-check` apply to composed references; an unknown `checkId` fails.
- Allowed `append` targets are the fixed resolved files, `audit/references/*.md` and `audit/templates/*.md`; `replace` allows the same targets except `audit/references/*.md`.
- Overlay operations targeting `audit/index.md` (replace or append) must leave exactly one `{{AUDIT_CATEGORY_INDEX}}` marker in the resulting content; the marker is replaced after overlay operations are applied and validation fails when it is missing or duplicated.
- Sources are relative to the consumer `goat-rulebook/` directory, must stay inside it (`..` and leading `/` forbidden), and must exist.
- At most one `replace` per target is valid. Multiple `append` operations for one target are applied in order.
- No file delete operation exists; `remove-check` removes a single check only.
- Repository-specific non-audit content (gate relevance rules, unit/acceptance-test classification and rule tags, ignored paths, review deltas) is appended through the overlay; repository docs remain the source of project facts and are referenced rather than copied where possible. Test-convention checklists in `audit/unit-tests.md` and `audit/acceptance-tests.md` are thin indexes pointing to the repository's convention docs, not duplicate prose.
- Repository-specific audit checklist amendments use `replace-check` and `remove-check`, one check at a time; the category index in `audit/index.md` is regenerated from the final post-overlay references and any overlay edit to `audit/index.md` must preserve exactly one `{{AUDIT_CATEGORY_INDEX}}` marker. Category metadata (code, name, decision docs, diff triggers) is owned by the central audit pack manifest; changes to it are upstream changes.
- Shared-rule changes are never expressed by an overlay: they are reworked upstream in `antoinezanardi/goat-it-agents`.

## 6. Validation rules

Strict schema validation covers `registry.json`, every audit pack `manifest.json` (schemaVersion 2) and `audit/pointers.json`, and every consumer `overlay.json` (schemaVersion 2). Semantic validation must additionally enforce:

- every registry family path and repo audit-pack path exists; every repo entry `family` resolves to a declared family;
- pack manifest identity (`slug`, `kind`, `family`) matches its registry entry and directory; pack `files` targets are audit outputs only; every category `code` is unique; every `bundles.*.categories` code exists;
- every manifest files layer exists and follows shared → family → pack order with the correct family/pack prefixes; all required audit outputs are present;
- `audit.modules` is required, ordered and unique; every used module fragment has a pack category or an exclusion; every exclusion matches a fragment without a pack category;
- module fragments follow the module format, contain no `Look` and no literal repository path, and use `@decision` as their only `project:` value;
- pointers name only shared checks included in the pack, and their `projectDocs` are listed in the category `decisionDocs`;
- every category declares a `reference` and `decisionDocs`;
- check IDs are unique per composed pack, a module check ID is unique across all modules and no pack check reuses it; every `[n]` resolves and no source is unused;
- every audit category reference exists, has a unique output basename, and parses into unique semantic slug `[<CODE>-<UPPER-KEBAB-SLUG>]` check IDs for its category code;
- every check line carries valid attributes (`Evidence`, `Diff`, `Core`, `Severity`, optional `Look`, `Src`); `Diff` is `✓` only for `evidence: static`; check counts and Core counts match the category index generated from the final post-overlay reference files; checklists cite sources and never rely on training data;
- composed files contain no unresolved `{{AUDIT_CATEGORY_INDEX}}` marker after index generation;
- overlay operations use valid fixed targets, safe in-overlay source paths, at most one `replace` per target and no `replace` of an audit reference; `replace-check`/`remove-check` name existing composed checks; no operation escapes the overlay directory or targets `overlay.json`; an overlay that replaces or appends to `audit/index.md` preserves exactly one `{{AUDIT_CATEGORY_INDEX}}` marker;
- `scripts/rulebook/compose_audit_packs.py verify` enforces the module, pointer, ID, source and check-format rules; overlay rules are enforced at composition by adaptation;
- the consumer overlay never deletes or rewrites central sources; replacing a shared-only file requires a `description` explaining the repository-specific reason.

## 7. Maintaining packs and checklists

All pack authoring follows [`AUTHORING.md`](AUTHORING.md): strict professional quality bar, kind-universal vs repository-conformance checks, outcome-based criteria (no implementation paths or repository decisions inside criteria), coverage matrix/non-applicability justification, evidence feasibility and the pre-acceptance authoring checklist.

- **New repository audit pack:** add the `repos` entry in `registry.json`, create `packs/<slug>/manifest.json` and the audit source fragments/checklists it references, and add any genuinely family-wide shared fragment under `families/<family>/`. Never add non-audit files under `packs/<slug>/`.
- **New check:** allocate a new unique semantic slug `[<CODE>-<UPPER-KEBAB-SLUG>]` in the category reference (never take a next number), include every required attribute, cite fetched sources (never training data), and verify `Look` globs. Core marks follow `audit/index.md` rules. Counts in the generated category index are derived — never hand-maintain them.
- **Checklist amendment (Accepted risk / False positive / Not applicable):** a GOAT-audit run proposes the patch in its run workspace. Repository-specific amendments use `replace-check` or `remove-check` in the consumer overlay; shared amendments are reworked upstream. Decision notes stay in mapped decision docs per `audit/index.md`.
- **Removing, merging or rewriting checks:** a check slug is a permanent stable identity — never renumber or reuse it. Update the reference file and every reference or citation to the retired slug in the same change; decision notes keep the retired slug marked `(removed)`; re-validate unique slugs and generated totals.
- **Decision notes:** never edit `.opencode/goat-rulebook/**` from an agent. The rulebook is managed output only.
