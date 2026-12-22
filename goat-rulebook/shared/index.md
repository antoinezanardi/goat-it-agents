# Goat Rulebook

This resolved Goat Rulebook is the single canonical source of review, gate, test-convention, triage and GOAT-audit checklists for this repository. It is composed from the shared Goat It baseline, generic family stack defaults, the repository's Goat Audit pack (audit files only) and any committed consumer overlay, then materialized as managed, **read-only** files under `.opencode/goat-rulebook/`.

Agent prompts do not duplicate these checklists. When a rulebook file applies to the work in front of you, read it.

## 1. How this rulebook is resolved and amended

- **Central source:** `antoinezanardi/goat-it-agents/goat-rulebook/` owns the shared baseline, generic family stack defaults (`families/<kind>/`) shared audit modules (`shared/audit/modules/<module>/`, checks organised by topic) and the repository Goat Audit packs (`packs/<slug>/`, audit checklists, pointers and metadata only), with strict schemas in `schemas/`.
- **Resolution:** adaptation selects the audit pack from the profile's `repo.slug` and `repo.kind` through `goat-rulebook/registry.json`. Non-audit files compose shared + generic family layers + consumer overlay; audit files compose shared audit core + optional family audit layer + audit pack + consumer overlay; each category reference merges the pack's chosen modules with its pack-only checks. The category index in `audit/index.md` is rendered from the audit manifest and the final composed, overlaid reference check lines.
- **Consumer overlay:** the consuming repository owns a committed `goat-rulebook/` source directory with `overlay.json` (`append`; `replace`, not allowed on audit references; `replace-check` and `remove-check` for a single audit check; no file delete). It carries repository-specific non-audit rules (gate relevance, test checklists, ignored paths, review deltas) and repository-specific audit checklist amendments. The normal repository change cycle applies them; adaptation re-composes `.opencode/goat-rulebook/`. Repository docs (`AGENTS.md`, `docs/*`) remain authoritative for project facts.
- **Shared, family and audit-pack changes** are reworked upstream in `antoinezanardi/goat-it-agents` — never by editing `.opencode/goat-rulebook/**`.
- **Managed files:** `.opencode/goat-rulebook/**` is generated and read-only. Never edit it directly; edits are overwritten by the next adaptation.
- **Checklist amendment proposals** produced during audits are written to the audit run workspace (`checklist-amendments.md`) and never applied by the auditor. Repository-specific amendments land in the consumer overlay; shared amendments are reworked upstream.
- **Friction log:** rulebook gaps or wrong rules are recorded in each agent's `## Friction log`. Aggregation and ask-first issue creation follow `AGENTS.md` §8.

## 2. Authority and precedence

- **Project facts:** the repository's `AGENTS.md` and `docs/architecture.md` are authoritative for stack, architecture, scripts, quality-gate order, conventions and environment.
- **Shared checklists and workflows:** this rulebook is authoritative for review checklists, gate relevance and auto-fix constraints, unit/acceptance test conventions, triage interaction, and GOAT-audit checks and procedures.
- **Recorded decisions are binding:** entries in a mapped decision doc's `## GOAT audit decisions` section and documented decisions in mapped decision docs are honored until their revisit condition is met.
- **Conflict rule** (`AGENTS.md` §1): project-specific facts win; shared workflow, safety and permission rules win unless the consuming repository explicitly overrides them in profile `deviations`.
- **Evidence rule:** every claim cites `file:line`, command output, an artifact or a fetched source; anything that cannot be proven is marked `⚠️ UNVERIFIED`. Library, framework, API or tool behavior is verified through `docs-fetcher`/Context7 (one library or tool per dispatch), never from training data.
- **Safety baseline:** secrets and `.env*` rules, no destructive operations, and mutation only through `git-operator` as defined in `AGENTS.md`.

## 3. File map

| File | What it owns |
|---|---|
| `index.md` | This entry point: resolution, authority, file map, selective loading map and conventions. |
| `review.md` | Review checklist: architecture and file placement, naming, companions, dependencies, code conventions, Definition of Done/domain invariants, security, configuration/documentation drift, ignored paths and verdict blockers. |
| `gates.md` | Quality-gate execution contract: step order, relevance rules for skipping, auto-fix constraints, family/consumer-overlay-specific safe commands and prohibitions. |
| `audit/unit-tests.md` | Unit-test audit contract: classification method, violation/reporting rules, fix discipline and the repository tag index/established patterns appended from the consumer overlay (pointing to the repo's unit-testing docs). |
| `audit/acceptance-tests.md` | Acceptance-test audit contract: classification method, violation/reporting rules, acceptance-test execution rules pointer, fix discipline and the repository tag index/established patterns appended from the consumer overlay (pointing to the repo's acceptance-testing docs). |
| `triage.md` | Shared triage interaction contract: compact triage list first, then one full Review Point Card per point, one `question` per point (tailored options + `Elaborate`), never batched by default, decision summary. |
| `audit/index.md` | GOAT-audit contract: modes (full, partial, diff, plan, design), iron rules, check format/IDs/outcomes, Core tier, severity/grading/release verdicts, category index and triggers, decision-note protocol, diff-mode procedure and checklist maintenance. |
| `audit/evidence.md` | Evidence tiers, safe audit commands, runtime probes, measured-data rules and pack-specific evidence profile. |
| `audit/triage.md` | Audit triage flow: finding-to-artifact mapping (public issue, private draft advisory, decision note), duplicates, follow-up log, Appendix B reconciliation and `git-operator` handoffs. |
| `audit/references/*.md` | Category checklists — one file per audit category; each check carries a stable ID, evidence type, diff/core marks, severity, optional look globs and sources. |
| `audit/templates/*.md` | Full audit report template, explorer/verifier return formats, public issue and private advisory payloads, decision-note and follow-up row templates. |

## 4. Selective loading map

Load only what the current work needs. Use headings and each reference's `## Contents` to jump to relevant sections; read a rule in full before applying it to changed files; never paste the whole rulebook into a prompt.

| Consumer | Always read | Read only when relevant | Do not load |
|---|---|---|---|
| `brainstormer` (design mode) | `index.md`; `audit/index.md` design-mode rules, category index and decision protocol; mapped decision docs in full | Core checks (10–20) of triggered audit references; `audit/unit-tests.md` / `audit/acceptance-tests.md` when tests are in design scope | Full audit references, `audit/evidence.md`, `audit/triage.md`, templates |
| `plan-writer` (plan mode) | `index.md`; `review.md`; `audit/index.md` plan-mode rules and category index; mapped decision docs | Triggered references' Core `Diff: ✓` checks; `audit/unit-tests.md` / `audit/acceptance-tests.md` when the plan contains test steps | Full audit references, evidence, triage, templates |
| `implementer` | Rules in `review.md` that touch the files being changed | `audit/unit-tests.md` / `audit/acceptance-tests.md` when writing tests; `gates.md` when running scoped checks | GOAT audit references not embedded in the task |
| `final-reviewer` (diff mode) | `index.md`; `review.md`; `audit/index.md` diff-mode procedure; mapped decision docs for triggered categories | `audit/unit-tests.md` / `audit/acceptance-tests.md` when the diff touches those tests; triggered references' in-scope Core checks | Full audit references, `audit/evidence.md`, `audit/triage.md`, report templates |
| `gatekeeper` | `gates.md`; relevant sections of `review.md` before applying an auto-fix | `audit/unit-tests.md` / `audit/acceptance-tests.md` when fixing those tests | Audit references and templates |
| `orchestrator` | `triage.md` when triaging findings; `audit/index.md` decision-note protocol and mapped decision doc when recording a GOAT decision | Relevant review/test rules for a finding under triage | Full audit references, evidence |
| `receiving-code-review` | `triage.md`; `review.md` | `audit/unit-tests.md` / `audit/acceptance-tests.md` when feedback touches tests; `audit/index.md` and mapped decision docs when a point maps to GOAT | `audit/evidence.md`, report templates |
| `goat-auditor` | `index.md`; `audit/index.md` in full; `audit/evidence.md`; `audit/triage.md`; `audit/templates/*`; mapped decision docs in full | `audit/references/*` for selected categories; `review.md` and `triage.md` during triage | Untriggered audit categories |
| `git-operator` | — | `triage.md` label/artifact conventions on demand | Other rulebook files |
| `docs-fetcher` | — | Reference path only | All checklists |

## 5. Conventions across files

- **Fixed documentation paths:** architecture is always `docs/architecture.md`; specs live in `docs/specs/`; plans in `docs/plans/`; audits in `docs/audits/` (gitignored in feature branches and published to `goat-plans` via `git-operator`).
- **Shared status codes:** `DONE`, `DONE_WITH_CONCERNS`, `BLOCKED`, `NEEDS_CONTEXT`, `NEEDS_PROBE`, `PASS`, `FAIL`.
- **Question tool:** every user-facing `question` call follows the `Elaborate` contract in `AGENTS.md` §4 (one question at a time; an `Elaborate` option is always present; selecting it re-explains the same question without treating it as an answer).
- **Severity and grades:** the audit contract defines the single severity scale, grade formula, release verdict and priority mapping (`audit/index.md`).
- **Names:** generated definitions and rulebook files use only canonical catalog names and current workflow paths.
- **No training-data facts:** external behavior is fetched and cited; checklist sources are maintained and verified.

## 6. Maintenance and validation

- All rulebook sources are validated against strict JSON Schemas (`schemas/goat-rulebook-registry.schema.json`, `schemas/goat-rulebook-pack.schema.json`, `schemas/goat-rulebook-overlay.schema.json`) plus semantic validation.
- Semantic rules: registry, audit pack, family and profile consistency; packs contribute only to audit outputs; every manifest layer and reference exists; layer order is shared → family → pack; every fixed output file is produced; check IDs follow the unique semantic slug format per category and check lines carry valid attributes; generated category index totals match the reference files; overlay operations only touch allowed fixed targets and never escape the overlay directory; the consumer overlay never deletes.
- Central catalog and every adapted repository run the same validation. A rulebook change is complete only when schema and semantic validation pass.
