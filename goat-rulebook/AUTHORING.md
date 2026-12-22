# Goat Audit Pack Authoring Standard

This central-only document defines how Goat Audit packs (`goat-rulebook/packs/<slug>/`), shared audit modules (`goat-rulebook/shared/audit/modules/`) and kind-universal audit references (`goat-rulebook/families/<kind>/audit/`) are written, reviewed and migrated. The goal is to deliver **professional products on every relevant aspect**: strict on quality, reasonable in method.

## Table of Contents

- [Audience](#audience)
- [Related guides](#related-guides)
- [1. Quality bar: strict and reasonable](#1-quality-bar-strict-and-reasonable)
- [2. Terminology and check classes](#2-terminology-and-check-classes)
- [3. Criterion rules](#3-criterion-rules)
- [4. Titles, check lines and category files](#4-titles-check-lines-and-category-files)
- [5. Manifest and metadata rules](#5-manifest-and-metadata-rules)
- [6. Coverage and applicability](#6-coverage-and-applicability)
- [7. Severity, Core and evidence feasibility](#7-severity-core-and-evidence-feasibility)
- [8. Pack authoring checklist (required before a pack is accepted)](#8-pack-authoring-checklist-required-before-a-pack-is-accepted)
- [9. Migration policy (current decision)](#9-migration-policy-current-decision)

## Audience

Rulebook authors, maintainers and auditors.

## Related guides

- [`README.md`](README.md) — Goat Rulebook source catalog and composition.
- [`docs/architecture.md`](../docs/architecture.md) — repository layout, template↔harness mapping, placeholders, rules and harness regeneration.
- [`AGENTS.md`](../AGENTS.md) — project instructions, shared rules and quality gate.

## 1. Quality bar: strict and reasonable

**Strict means:**
- Criteria express the **professional standard**, not a snapshot of what the repository currently does. "Documented" is not sufficient when documentation can drift — checks verify enforcement and consistency, not mere presence.
- **Completeness:** every relevant professional dimension is covered (security, privacy, supply chain, CI/CD, runtime, operations, reliability/DR, domain correctness, performance, accessibility, i18n, UX, architecture, stack correctness, code quality, testing, docs, agent tooling) or explicitly declared not applicable with a reason in the pack prose. Silent gaps are defects.
- **Critical ⇒ Core.** Evidence is required for every verdict; numbers are computed from recorded commands.
- Exceptions exist only as recorded decisions with rationale and a `Revisit when` trigger.
- Skill-mandated controls are enforced, not suggested: no `should`, no vague adjectives (`proper`, `robust`, `adequate`, `clean`) without a measurable condition, no unverifiable aspiration.

**Reasonable means:**
- Criteria are **outcome-based and verifiable**; they never prescribe internal implementation, files, classes, directories or code recipes.
- Repository decisions live in mapped decision docs; criteria reference them.
- One check verifies one property; no compound clauses that can fail independently.
- Deterministic gates are not duplicated as checklist items unless the check verifies the gate exists, covers the surface and cannot be bypassed.
- Every check has a collectible evidence method in the pack's `audit/evidence.md` or an explicit `manual` verification method.

## 2. Terminology and check classes

| Term | Meaning |
|---|---|
| **Kind-universal check** | Reusable for any repository of kind `api`, `web` or `infra`. Lives in `families/<kind>/audit/`. Must be **domain-neutral, product-neutral and implementation-neutral** — no repository paths, product names, domain nouns, current counts or stack-specific code recipes inside the criterion. |
| **Shared module check** | Applies to every repository using its topic module (`shared/audit/modules/<module>/<code>.md`). Holds no `Look` and no repository path; the pack supplies them through `audit/pointers.json`. |
| **Repository-conformance check** | Verifies this repository's documented decisions, architecture and product contracts. Lives in `packs/<slug>/audit/`. Still follows every criterion rule and points to mapped decision docs for specifics. |
| **Repository decision** | A policy, value set, limit, inventory, naming rule, product rule or exception owned by a mapped decision doc / repository doc. Never copied into a criterion. |

**Layering:** shared audit core (process only) → family kind-universal checks → repository pack conformance checks. A category whose checks are fully kind-universal may live in the family layer and be referenced directly by packs; otherwise the pack owns its category reference file. Never duplicate the same check in two places. Consumer overlay amendments replace or remove one check, or append against the fixed overlay contract.

**Placement rule:** a check belongs in a module only if it applies to every repository using that module (rules: [`README.md`](README.md) §2). Otherwise it stays in the pack. A check lives in exactly one place.

**Merge rules** (when checks from several packs become one shared check):

- Strictest wins: highest severity; `Core: ✓` if any side had it; one ID. Where one side is stricter or split finer, adopt the stricter version.
- Keep an existing slug when it is stack-neutral; otherwise allocate a neutral one.
- Evidence and Diff are the method that verifies the adopted criterion.
- Values that differ (limits, windows, levels) move to decision docs ("the documented …").
- Conflicting demands are worded "follows the documented policy" when still meaningful; otherwise each stays pack-specific.

## 3. Criterion rules

Every check criterion must satisfy **all** of these rules:

- **CR1 — Outcome over implementation.** State the verifiable property; put file/component/directory/class/library/config locations in `Look` and `Src`, never the criterion.
- **CR2 — Decisions referenced, not copied.** Business rules, value sets, limits, route/field inventories, locale lists, titles, product vocabulary, thresholds and exceptions are referenced as “the documented contract/limits/policy” with `Src: project: <doc>`. Never embed the inventory itself in the criterion.
- **CR3 — Durable and non-exhaustive.** No current-state snapshots or counts (“six locales”, “three image tags”, “the six Vitest projects”). Examples are illustrative (“for example”) and never define the requirement. The criterion stays true as the product grows.
- **CR4 — One property per check.** A single testable predicate; do not chain independent requirements with “and” where one could pass while another fails. Split them into separate checks (new packs) — do not merge unrelated outcomes.
- **CR5 — Declarative and measurable.** Present tense (“Every…”, “No…”, “Each…”); no `should`; no vague adjectives. State the exact pass condition, threshold or observable behaviour.
- **CR6 — Standards may state standard values.** Universal thresholds from external standards (for example WCAG contrast ratio, HSTS `max-age ≥ 31536000` if the pack's documented policy adopts it, TLS 1.2/1.3) may appear when backed by a fetched source in `## Sources`; repository-specific values stay in decision docs.
- **CR7 — No remediation essay.** The criterion describes the pass condition only; remediation belongs in report findings and issues.
- **CR8 — No duplicate gate rule.** Do not restate a lint/format rule already enforced by a deterministic gate unless the check verifies enforcement exists, covers the full surface and cannot be bypassed.
- **CR9 — Version-sensitive behavior is tagged.** Use `(verified: <library> <x.y[.z]>)` and re-verify on installed major/minor changes; exact patch-level values belong in the verification metadata or decision doc, never inside a durable criterion.
- **CR10 — Canonical names only.** Criteria, titles, sources and overview prose reference only canonical Goat It skills, commands, agents and current workflow paths.

### Before/after examples

- **API — SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD**
  - Before: “Every business controller route is protected by exactly one API-key guard matching its audience; only the routes documented as public in `docs/api-contract.md` are unguarded…”
  - After: “Every non-public endpoint requires the API key of its audience; only endpoints documented as public are reachable without a valid key.” · `Look: src/**/http/**` · `Src: project: docs/api-contract.md`
- **API — LOGIC-CREATION-STATUS-DERIVED**
  - Before: “Every creation command derives its initial status through a domain rule, and no creation DTO or contract accepts a status…”
  - After: “Every creation operation derives the initial lifecycle state from domain rules; clients cannot submit or override it.” · `Src: project: docs/domain-logic.md`
- **API — I18N-PARSING-CONTRACT-CONSISTENT**
  - Before: parsing-table examples (`fr-FR, fr;q=0.9` serves `fr`, `En` serves `en`, …)
  - After: “Locale resolution follows the documented `Accept-Language` parsing contract end to end.” · `Src: project: docs/i18n.md`
- **API — ARCH-APPLICATION-SHELL-PURE-COMPOSITION**
  - Before: literal list of files contained in `src/app/`
  - After: “The application shell composes the application without owning domain rules or persistence logic.” · `Look: src/app/**` · `Src: project: docs/architecture.md`
- **Web-game A11Y — A11Y-AUTOMATED-SCAN-DOCUMENTED-RULE-SET** (illustrative)
  - Before: exact `AXE_TAGS` array and rule names
  - After: “Automated accessibility scans apply the documented WCAG 2.2 AAA rule set and reporting profile.” · `Look: tests/acceptance/**, configs/**` · `Src: project: docs/accessibility.md` + fetched WCAG source
- **Web-game LOGIC — LOGIC-PLAYABLE-SURFACE-INFORMATION** (illustrative)
  - Before: enumerated card elements (`statement, answer, context, trivia, sources, primary theme…`)
  - After: “Every playable question surface exposes all information the documented rules promise to the game master.” · `Look: app/**/*.vue, content/*/rules.md` · `Src: project: content/*/rules.md`
- **Web-game UX — UX-DOCUMENTED-PRODUCT-VOCABULARY** (illustrative)
  - Before: enumerated game vocabulary list
  - After: “User-facing copy uses the documented product vocabulary and exposes no transport, storage or implementation terms.” · `Src: project: docs/ux.md`, `docs/i18n.md`
- **Infra (new pack example)**
  - “Every published container port binds loopback only.” · `Look: compose/**` · `Src: project: docs/security-model.md`
  - “No database service publishes a container port.” · `Look: compose/**` · `Src: project: docs/security-model.md`
  - “No service runs privileged.” · `Look: compose/**, scripts/**` · `Src: project: docs/security-model.md`
  - “No service adds Linux capabilities.” · `Look: compose/**, scripts/**` · `Src: project: docs/security-model.md`
  - “No service uses host networking.” · `Look: compose/**` · `Src: project: docs/security-model.md`
  - “Configuration drift is rejected by a guard.” · `Look: scripts/**` · `Src: project: docs/security-model.md`
- **Strictness upgrade — rate limits**
  - Weak: “Documentation lists the rate limits.”
  - Strict: “Rate limits are documented, enforced at runtime for every public entry point, and tested for drift.” · `Src: project: docs/security.md`
- **Strictness upgrade — backups**
  - Weak: “Documentation lists the backup procedure.”
  - Strict: “The backup procedure is documented, executable, and its restore path is verified by an automated test.” · `Src: project: docs/operations.md`

## 4. Titles, check lines and category files

- **Title:** short outcome phrase, sentence case, no trailing period, no file paths/code recipes, unique within the category; cited as `[<CODE>-<UPPER-KEBAB-SLUG>] Title`.
- **Check line (exact attribute order):**
  ```markdown
  - **[<CODE>-<UPPER-KEBAB-SLUG>] Short title** — <criterion>.
    Evidence: `<static|artifact|command|runtime|manual>` · Diff: <✓|✗> · [Core: ✓ ·] Severity: <critical|high|medium|low|info> · [Look: `<glob>`[, `<glob>`] ·] Src: [n][, project: path[ §n]]
  ```
  - `Diff: ✓` only when Evidence is `static`; `✗` otherwise.
  - `Core: ✓` only under the Core rules (§7).
  - Module check lines carry no `Look` and end with `Src: [n][, project: @decision]`; `Look` globs and decision docs come from the pack's `audit/pointers.json`. Module source numbers are local to the file.
  - `Look` is optional for category-wide checks; every glob must match at least one existing path when validated against the repository, except globs explicitly declared pending consumer migration in the pack `audit/index.md`.
  - `Src` is required; every `[n]` resolves into the file's `## Sources`; every `project:` path exists in the repository, is a mapped decision doc whose creation is tracked by an issue on that repository, or is a canonical-harness path explicitly declared pending consumer migration in the pack `audit/index.md`.
  - Bracketed digits `[n]` in preamble/prose, check titles and criteria are source citations: every one must resolve in the fragment's `## Sources` and is renumbered at composition; do not use that form for markdown link text, inline code indices or requirement IDs.
  - Only the Evidence value and Look globs are backticked in check lines; the Diff and Severity placeholder values are not.
- **IDs:** `[<CODE>-<UPPER-KEBAB-SLUG>]` — uppercase kebab-case slug of 2–6 meaningful words derived from the check title or outcome, unique per category. The slug is a permanent stable identity: never renumber or reuse it. New checks allocate a new unique slug; removing a check deletes its check line and its decision note keeps the retired slug marked `(removed)`. All references use the slug format.
- **Category reference file structure:**
  - `# <CODE> — <Category>`
  - 1–2 paragraph scope and professional bar
  - `**Decision doc:** ...` and `**Not in this category:** ...` boundaries
  - `## Contents`
  - Themed numbered sections containing checks
  - `## Sources` with fetched/verified references only
  - No diff-trigger table inside the reference (the manifest owns triggers).
- **Module file structure:** `# <CODE> — <module> module`, unnumbered `## <Section title>` sections holding only checks, then `## Sources`. Same-titled module and pack sections are merged at composition.

## 5. Manifest and metadata rules

- `manifest.json` matches `schemas/goat-rulebook-pack.schema.json` (schemaVersion 2): `audit.modules` is ordered, unique and required (may be empty); `audit.moduleExclusions` names the category codes of a used module deliberately left out.
- `audit/pointers.json` matches `schemas/goat-rulebook-pointers.schema.json` and names only shared checks included in the pack.
- A decision doc cited by a shared check is listed in the category's `decisionDocs` and obeys the existence-or-tracked rule below.
- Manifests and pack prose never state check or Core counts; `scripts/rulebook/compose_audit_packs.py` reports them.
- Categories: concise uppercase code, display name, one reference checklist source, at least one mapped decision document (first = primary where decision notes are appended), minimal explicit `diffTriggers`, optional `bundles` for named partial-audit scopes.
- Categories are ordered meaningfully; boundaries in each reference name where neighboring concerns live.
- Every mapped decision doc exists in the repository, or its creation is tracked by an issue on the repository with its title and scope stated in pack prose (`audit/index.md` §7).
- The pack's `audit/index.md` prose supplies decision-doc mapping, category boundaries, design triggers table, diff-mode TEST strategy identification and new-document expectations.
- `audit/evidence.md` defines the exact evidence profile: Tier 1/2/3 commands, file names, category eligibility, preflight probes, runtime probes/URLs/limits and any tracked incremental-state rule. Every non-manual check's evidence type must be collectible by this profile.

## 6. Coverage and applicability

- **Coverage matrix:** each relevant professional dimension is covered by a category or declared not applicable with a reason in pack prose (for example, PWA/SEO goals on an authenticated admin app only when documented). No silent omissions.

## 7. Severity, Core and evidence feasibility

- Severity scale per `audit/index.md` §5.1; default severity is the failure impact. Auditors may move one level only with written justification inside the finding; verifiers restore unjustified moves.
- **Core tier:** critical checks are always Core; high checks are Core when failure breaks a core flow, exposes data, breaks the release, deindexes/deranks the product or corrupts data; medium checks are Core only for project-wide invariants in `AGENTS.md`; target 10–20 % of the pack for new packs; a migrated pack preserving existing Core marks (§9) is accepted up to its measured migration ceiling, reported by `compose_audit_packs.py verify`.
- **Evidence feasibility check:** static/command/artifact/runtime/manual must map to a defined collection path or opt-in probe in `audit/evidence.md`. A check requiring an unavailable evidence tier must be redesigned or moved to an opt-in/manual method — never accepted as permanently `UNVERIFIED`.

## 8. Pack authoring checklist (required before a pack is accepted)

- [ ] Categories, category order, codes and boundaries defined; relevant dimensions covered or not-applicable reasons recorded.
- [ ] Mapped decision docs listed; primary decision docs chosen; absent mapped decision docs tracked by issues with titles/scopes.
- [ ] Check classes known (kind-universal vs repository-conformance); no duplicate checks across modules/family/packs/categories; the placement rule (§2) holds.
- [ ] Every criterion satisfies CR1–CR10 (outcome-only, decisions referenced, durable, single property, measurable, cited standards, no gate duplication, version tags, canonical names only).
- [ ] Every title/line follows §4; IDs are unique slug format; attributes in order; Diff ✓ only static; Look globs exist in the target repo or are explicitly declared pending consumer migration in the pack index; Sources fetched and resolvable.
- [ ] Severity/Core calibrated per §7; Core ratio within 10–20 % (new packs) or within the §9 migration ceiling for migrated packs preserving existing Core marks.
- [ ] Evidence profile complete for every check; Tier 2/3 category eligibility and probes defined; tracked-state rules stated.
- [ ] Manifest and pointers validate against their schemas; `compose_audit_packs.py verify` passes; counts are reported by `compose_audit_packs.py`, never hand-written.
- [ ] Canonical names/paths only; no repository doc prose duplicated.

## 9. Migration policy (current decision)

For existing API and web-game packs:
- Checks move into shared modules under the §2 merge rules. No existing check is dropped without a named successor, and no severity or Core mark is downgraded; `compose_audit_packs.py compare` proves it against a baseline with a migration map.
- All migrated sources use canonical names and current workflow paths.
- **Core ceiling for migrated packs:** the ceiling is the measured ratio after migration, as reported by `compose_audit_packs.py verify`; Core marks are never removed to satisfy the ratio.
- New packs (infra, web-admin) are authored directly under this standard.
