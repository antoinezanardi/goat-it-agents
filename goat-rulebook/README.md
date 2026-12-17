# Goat Rulebook — central source catalog

This directory is the canonical source of the **Goat Rulebook** for Goat It repositories. Consuming repositories never read it directly: adaptation resolves their repository profile through `registry.json`, composes the selected layers into fixed managed files under `.opencode/goat-rulebook/`, and records provenance in `.opencode/goat-it-agents.lock.json`.

## Table of Contents

- [Audience](#audience)
- [Related guides](#related-guides)
- [1. Ownership and layers](#1-ownership-and-layers)
- [2. Source layout](#2-source-layout)
- [3. Fixed resolved layout](#3-fixed-resolved-layout)
- [4. Resolution and composition](#4-resolution-and-composition)
- [5. Consumer overlay contract](#5-consumer-overlay-contract)
- [6. Lock file](#6-lock-file)
- [7. Validation rules](#7-validation-rules)
- [8. Maintaining packs and checklists](#8-maintaining-packs-and-checklists)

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
| Family | `goat-rulebook/families/<family>/` | `antoinezanardi/goat-it-agents` | Generic stack defaults for `api`, `web` and `infra` repositories, plus optional shared audit reference layers. Repository docs stay authoritative for project facts. |
| Audit pack | `goat-rulebook/packs/<slug>/` | `antoinezanardi/goat-it-agents` | **Goat Audit pack only**: audit manifest, category checklists, decision-doc/trigger metadata, evidence/triage additions and audit templates. |
| Consumer overlay | `goat-rulebook/` at the consuming repository root | Consuming repository | Repository-specific non-audit rulebook content (gate relevance rules, unit/acceptance-test checklists, ignored paths) and repository-specific audit checklist amendments. |

- Shared, family and audit-pack changes are reworked upstream in `antoinezanardi/goat-it-agents`.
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
  families/<family>/
    review.md gates.md ...          # generic stack defaults (optional per file)
    audit/...                       # optional shared audit layers/references
  packs/<slug>/                     # Goat Audit pack only
    manifest.json
    audit/index.md evidence.md triage.md
    audit/references/*.md
    audit/templates/*.md            # optional additions/overrides
```

Schemas:

- `schemas/goat-rulebook-registry.schema.json` — `registry.json`.
- `schemas/goat-rulebook-pack.schema.json` — every `packs/<slug>/manifest.json` (audit outputs only).
- `schemas/goat-rulebook-overlay.schema.json` — consuming repository `goat-rulebook/overlay.json`.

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
7. Copy each `manifest.audit.categories[].reference` file into `audit/references/<basename>.md`; duplicate output basenames are invalid.
8. Apply the consumer overlay operations in declaration order (see §5). An overlay that replaces or appends to `audit/index.md` must leave exactly one `{{AUDIT_CATEGORY_INDEX}}` marker in the resulting content; validation fails otherwise.
9. Generate the audit category index table from `manifest.audit.categories` plus the counts parsed from the final post-overlay reference files, and replace the `{{AUDIT_CATEGORY_INDEX}}` marker in the final composed `audit/index.md` with that table and its totals line. No unresolved marker may remain.
10. Prepend the generated **Resolved pack** block to the composed `index.md` (using the final overlay operation count):
   `> **Resolved pack** — repository \`<slug>\` · kind \`<kind>\` · family \`<family>\` · audit pack \`<pack>\` · upstream \`antoinezanardi/goat-it-agents@<commit>\` · overlay \`goat-rulebook/overlay.json\` (<n> operation(s)) · managed read-only.`
11. Validate the composed result (§7) and write the managed files plus `.opencode/goat-it-agents.lock.json`.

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
  "schemaVersion": 1,
  "operations": [
    {
      "op": "append",
      "target": "gates.md",
      "source": "fragments/gates-relevance.md",
      "description": "Repository-specific gate relevance rules"
    },
    {
      "op": "replace",
      "target": "audit/references/sec-application-security.md",
      "source": "audit/references/sec-application-security.md",
      "description": "Applied [SEC-PRODUCTION-API-DOCS-PUBLIC-ACCESS-RESTRICTION] Accepted risk amendment"
    }
  ]
}
```

- `append` appends the source fragment after the composed target content, separated by a blank line.
- `replace` replaces the composed target content entirely with the source file.
- Allowed targets are the fixed resolved files, `audit/references/*.md` and `audit/templates/*.md`.
- Overlay operations targeting `audit/index.md` (replace or append) must leave exactly one `{{AUDIT_CATEGORY_INDEX}}` marker in the resulting content; the marker is replaced after overlay operations are applied and validation fails when it is missing or duplicated.
- Sources are relative to the consumer `goat-rulebook/` directory, must stay inside it (`..` and leading `/` forbidden), and must exist.
- At most one `replace` per target is valid. Multiple `append` operations for one target are applied in order.
- No delete operation exists.
- Repository-specific non-audit content (gate relevance rules, unit/acceptance-test classification and rule tags, ignored paths, review deltas) is appended through the overlay; repository docs remain the source of project facts and are referenced rather than copied where possible. Test-convention checklists in `audit/unit-tests.md` and `audit/acceptance-tests.md` are thin indexes pointing to the repository's convention docs, not duplicate prose.
- Repository-specific audit checklist amendments replace the affected `audit/references/<category>.md` file; the category index in `audit/index.md` is regenerated from the final post-overlay references and any overlay edit to `audit/index.md` must preserve exactly one `{{AUDIT_CATEGORY_INDEX}}` marker. Category metadata (code, name, decision docs, diff triggers) is owned by the central audit pack manifest; changes to it are upstream changes.
- Shared-rule changes are never expressed by a replace overlay: they are reworked upstream in `antoinezanardi/goat-it-agents`.

## 6. Lock file

Adaptation records provenance in `.opencode/goat-it-agents.lock.json` managed by the consuming repository: upstream commit, profile hash, registry/audit-pack/family selection, layer sources and hashes, overlay operations and source hashes, managed output hashes and adaptation timestamp. The lock file schema is not shipped yet; it will be documented with the future adaptation guide and prompt.

## 7. Validation rules

Strict schema validation covers `registry.json`, every audit pack `manifest.json` and every consumer `overlay.json`. Semantic validation must additionally enforce:

- every registry family path and repo audit-pack path exists; every repo entry `family` resolves to a declared family;
- pack manifest identity (`slug`, `kind`, `family`) matches its registry entry and directory; pack `files` targets are audit outputs only; every category `code` is unique; every `bundles.*.categories` code exists;
- every manifest files layer exists and follows shared → family → pack order with the correct family/pack prefixes; all required audit outputs are present;
- every audit category reference exists, has a unique output basename, and parses into unique semantic slug `[<CODE>-<UPPER-KEBAB-SLUG>]` check IDs for its category code;
- every check line carries valid attributes (`Evidence`, `Diff`, `Core`, `Target`, `Severity`, optional `Look`, `Src`); `Diff` is `✓` only for `evidence: static`; check counts, Core counts and Reach counts match the category index generated from the final post-overlay reference files; checklists cite sources and never rely on training data;
- composed files contain no unresolved `{{AUDIT_CATEGORY_INDEX}}` marker after index generation;
- overlay operations use valid fixed targets, safe in-overlay source paths, at most one `replace` per target; no operation escapes the overlay directory or targets `overlay.json`; an overlay that replaces or appends to `audit/index.md` preserves exactly one `{{AUDIT_CATEGORY_INDEX}}` marker;
- the consumer overlay never deletes or rewrites central sources; replacing a shared-only file requires a `description` explaining the repository-specific reason.

## 8. Maintaining packs and checklists

All pack authoring follows [`AUTHORING.md`](AUTHORING.md): strict professional quality bar, kind-universal vs repository-conformance checks, outcome-based criteria (no implementation paths or repository decisions inside criteria), mandatory platinum aims (`Target: reach`) where a higher target exists, coverage matrix/non-applicability justification, evidence feasibility and the pre-acceptance authoring checklist.

- **New repository audit pack:** add the `repos` entry in `registry.json`, create `packs/<slug>/manifest.json` and the audit source fragments/checklists it references, and add any genuinely family-wide shared fragment under `families/<family>/`. Never add non-audit files under `packs/<slug>/`.
- **New check:** allocate a new unique semantic slug `[<CODE>-<UPPER-KEBAB-SLUG>]` in the category reference (never take a next number), include every required attribute, cite fetched sources (never training data), and verify `Look` globs. Core and `Target: reach` marks follow `audit/index.md` rules. Counts in the generated category index are derived — never hand-maintain them.
- **Checklist amendment (Accepted risk / False positive / Not applicable):** a GOAT-audit run proposes the patch in its run workspace. Repository-specific amendments replace the affected reference file through the consumer overlay; shared amendments are reworked upstream. Decision notes stay in mapped decision docs per `audit/index.md`.
- **Removing, merging or rewriting checks:** a check slug is a permanent stable identity — never renumber or reuse it. Update the reference file and every reference or citation to the retired slug in the same change; decision notes keep the retired slug marked `(removed)`; re-validate unique slugs and generated totals.
- **Decision notes:** never edit `.opencode/goat-rulebook/**` from an agent. The rulebook is managed output only.
