# GOAT audit

## 1. Overview

The GOAT audit ("Greatest Of All Time" × Goat It) is an exhaustive, evidence-based audit of the repository across the categories of its repository audit pack. The bar is a god-tier professional product, not "no obvious bug": judge the product as a user, client and operator would. A green pipeline never masks a missing control, a silent failure, an unbounded resource use or a test that asserts nothing.

A check is either a **conformance** check — the repository must match its documented decisions — or a **`Target: reach`** check — a platinum capability that must exist, and a documented deferral is a `GAP`, not a pass. Conformance alone can be green while the product is not platinum-ready.

The category checklists in `audit/references/` **are the audit contract**. Each check has a stable ID, one evidence type, a default severity, optional `Look` globs and cited sources. Four consumers read this contract:

| Consumer | Mode | Reads | Output |
|----------|------|-------|--------|
| `goat-auditor` via `/goat-audit` | Full or partial audit | this file, selected category references, templates, mapped decision docs | `docs/audits/GOAT-AUDIT-*.md`, GitHub issues/advisories/decision notes (via `git-operator`) |
| `final-reviewer` | Diff | this file, in-scope sections of triggered references, mapped decision docs | "GOAT audit (diff mode)" block |
| `plan-writer` | Plan (shift-left) | this file, Core checks of triggered references, mapped decision docs, spec `## GOAT constraints` | `GOAT checks:` line per task |
| `brainstormer` | Design (shift-left) | this file, Core checks of triggered references, mapped decision docs | `## GOAT constraints` and `## Constraints accepted as risks` in the spec |

The orchestrator also reads the decision-note protocol when the maintainer pushes back on a GOAT finding.

## 2. Iron rules

- **(a) Evidence for every claim.** A PASS, FAIL or N/A cites `file:line`, command output, an artifact path or a URL. No evidence, no verdict.
- **(b) No speculation.** A claim that cannot be proven is `⚠️ UNVERIFIED`, never FAIL and never PASS.
- **(b2) Numbers are computed, not estimated.** Any count, percentage or "N packages/files" claim in a finding is produced by a command whose output is in `evidence/` (for example `jq 'length'`, `wc -l`, a lockfile scan), and the command is cited. An uncomputed number is `⚠️ UNVERIFIED`, never a finding.
- **(c) Read-only.** Auditors never modify project files. The only writes allowed are the report, its run workspace, approved decision notes and the generated artifacts of audit commands (`dist/`, coverage output, tracked incremental test state). Generated artifacts are expected side effects: keep them and never revert or hand-edit them. Never bypass a permission denial; report it instead. `.opencode/goat-rulebook/**` is never writable: checklists are not auditor-editable.
- **(d) Library facts are verified, not remembered.** Any finding that depends on a library default, API or behavior is confirmed with `docs-fetcher` (or Context7/`webfetch` when the subagent is unavailable) before it is reported (§8).
- **(e) Decisions are binding.** Read the mapped decision doc in full. A `## GOAT audit decisions` entry has already reshaped the checklist it belongs to (§7); documented decisions are honored until their revisit condition is met.
- **(f) Read `docs/architecture.md`** in full before any audit, review or plan that touches project files.
- **(g) `Look` hints are starting points, never proof.** A glob tells you where evidence usually lives; the finding still needs `file:line`.
- **(h) Core gates, the full set audits.** Every change is gated on the **Core** checks of its triggered categories; the full set is for a full audit. A Core mark is part of the check contract, not a severity alias (§4.4).

## 3. Modes

- **Full audit** — procedure in `.opencode/commands/goat-audit.md` (agent `goat-auditor`): preflight, evidence tiers, one explorer per category, library verification, adversarial verification, report, triage; evaluates every check of the selected categories.
- **Partial audit** — the same procedure restricted to a chosen subset of categories (the run asks for the scope first unless arguments name categories). A partial report states the audited set in its header, prints `— not audited` for every other category in the scorecard, computes grades only for audited categories and labels the release verdict `partial (n/N)`. Its delta and Appendix B cover audited categories only.
- **Diff mode** — §10; used by `final-reviewer` on every review; evaluates the **Core** checks (§4.4) of the triggered categories, never the full set.
- **Plan mode (shift-left)** — `plan-writer` inherits the spec's `## GOAT constraints` when one exists, matches planned paths against the category index triggers **and decision-doc column**, reads the triggered references' **Core** `Diff: ✓` checks and the mapped decision docs, and writes a `GOAT checks:` line in every task.
- **Design mode (shift-left at spec time)** — `brainstormer` has no paths yet: it maps the feature's design areas to categories using the pack's design triggers, reads those references' **Core** checks that actually constrain the design (10–20 of them, never a whole category), and writes `## GOAT constraints` (check ID → design decision) and `## Constraints accepted as risks` in the spec. Every other check is deferred to plan and review.

A full audit is expensive: one explorer dispatch per category in waves, adversarial verification of every FAIL, a production build with coverage (and mutation where defined), an artifact inventory and secrets scan, and the opt-in runtime probes. State that cost when offering the category choice; a partial audit costs proportionally less.

## 4. Check format, IDs, outcomes

### 4.1 Check line format

```markdown
- **[SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD] Every business route is guarded by the audience API key** — <pass criterion with exact values, names, thresholds>.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Target: reach · Severity: high · Look: `src/contexts/**/http/controllers/**` · Src: [11], project: docs/security.md
```

- **Evidence** — exactly one of: `static` (source/config/docs/grep), `artifact` (built output or generated files), `command` (tool output: dependency audit, `gh api`, lint, tests…), `runtime` (running app: acceptance suite, local server, live URL), `manual` (needs a human: legal confirmation, credential rotation, visual judgment).
- **Diff** — `✓` only when Evidence is `static`; `✗` otherwise.
- **Core** — `✓` marks a check in the Core tier (§4.4); omitted otherwise. The category index records each category's Core count.
- **Target** — `reach` marks a platinum capability (§4.5); omitted means a conformance check. A reach check is never satisfied by a documented deferral.
- **Severity** — the default when the check fails (§5). Auditors may move it **one level** with a written justification **inside the finding** (e.g. "moved high → medium because …"), not in a summary. A severity move without that sentence is invalid: the adversarial verifier restores the checklist default and records `ADJUSTED: <moved> → <default>, no written justification`.
- **Look** — optional repository globs; every glob matched at least one path when the file was written.
- **Src** — `[n]` indexes into the file's `## Sources`, and/or `project: <repo path>` (optionally `§<n>`).
- `(verified: <library> <x.y[.z]>)` marks a library-dependent criterion. Re-verify when the installed major or minor differs.
- A removed check leaves no line (§11); its slug is never reused or reassigned.
- **Criterion scope (strict authoring standard).** A criterion states one durable, verifiable property at the professional standard, not a snapshot of current code:
  - no implementation prescription: component, class, file, directory, library or config names belong in `Look` and `Src`, never inside the criterion;
  - repository decisions (business rules, value sets, field/route/field inventories, locale lists, product vocabulary, limits, thresholds, titles, exceptions) belong in the mapped decision doc and are referenced as "the documented contract/limits/policy" with `Src: project: <doc>`, never copied into the criterion;
  - durable and non-exhaustive: no current counts or inventories ("three tags", "six locales", "the six suites"); examples are illustrative only;
  - one property per check; declarative present tense, measurable pass condition, no `should`, no vague adjectives; no remediation essay; no restatement of a rule already enforced by a deterministic gate unless the check verifies enforcement coverage and bypass-resistance;
  - universal standards may state their standard values (for example WCAG contrast ratio, TLS 1.2/1.3) with a fetched source in `## Sources`; repository-specific values stay in decision docs;
  - criteria, titles, sources and overview prose reference only canonical skills, commands, agent paths and current workflow names.

### 4.2 IDs

- Format `[<CODE>-<UPPER-KEBAB-SLUG>]`: uppercase category code, hyphen, then a short uppercase kebab-case slug of 2–6 meaningful words derived from the check's title or intended outcome (for example `[SEC-PLAINTEXT-KEY-BOOT-REMOVAL]`).
- A slug is unique within its category; the category code makes the check ID globally unique.
- IDs are permanent stable identities: a removal or merge deletes the check line, and its slug is never reused or reassigned; remaining checks keep their slugs unchanged. A decision note attached to a removed check keeps its retired slug marked `(removed)` (§7).
- The stable slug anchors finding fingerprints and cross-references: rewriting a check's criterion keeps its slug, and an older citation continues to resolve to the same check identity.
- A new check allocates a new unique slug within its category.
- Always cite a check as `[<CODE>-<SLUG>]` (its actual slug, for example `[SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD]`) in reports, reviews and decisions.

### 4.3 Outcomes (full audit)

| Outcome | Meaning |
|---------|---------|
| `PASS` | Holds, with cited evidence. |
| `FAIL` | Violated; produces a finding (§9) and a severity. |
| `N/A` | The check does not apply (reason given). |
| `⚠️ UNVERIFIED` | Cannot be proven (e.g. an opt-in probe was skipped); reason given. |
| `DECIDED` | Covered by a documented decision outside the `## GOAT audit decisions` sections (e.g. a known limitation in a mapped decision doc); cite `doc:line`. A GOAT decision note never yields `DECIDED` — it amends the checklist (§7). Not valid for a `Target: reach` check. |
| `GAP` | A `Target: reach` capability is absent. The missing capability is recorded in the Platinum backlog (§5.3); a GAP is not a conformance FAIL and never contributes grade points. |

Every check of every triggered reference gets one of these outcomes in a full or partial audit. Never omit a check.

### 4.4 Core tier

`Core: ✓` marks the checks that gate every change. `final-reviewer`'s diff mode, `plan-writer` and `brainstormer` evaluate the Core checks of the categories they trigger; a full audit evaluates every check of the selected categories.

- **Every critical check is Core.**
- A high check is Core when its failure can break a core flow, expose data, break the release, deindex the product or corrupt persisted data.
- A medium check is Core only when it encodes a project-wide invariant already enforced by `AGENTS.md`.
- The tier targets roughly 10–20 % of the set. The category index's `Core` column states each category's count and total; the pack's maintenance checks and the rulebook validator verify it.
- A Core check keeps its evidence type: diff mode evaluates the `Diff: ✓` ones and defers the `Diff: ✗` ones with a non-blocking ⚠️.

### 4.5 Target tier

`Target: reach` marks checks that define the platinum target (professional aims) rather than current conformance. Every pack defines reach aims where a higher professional target genuinely exists for a category; a category without aims states why in pack prose. A pack may define no reach checks only when no meaningful aim exists across its categories.

- A reach check is evaluated in full audits and in the mapped Core paths; its outcomes are `PASS`, `GAP`, `FAIL` or `⚠️ UNVERIFIED` (the capability cannot be proven, e.g. a `manual` check the human did not confirm — never a `GAP` and never a `PASS`). `GAP` means the capability is absent, whether or not the repository documents the deferral.
- A GAP is not a conformance FAIL: it adds no grade points and never blocks a merge by itself. It is reported in the Platinum backlog and in the `Platinum readiness` line (§5.3) so iteration reduces it over time.
- A decision note never turns a reach check into `DECIDED` and never rewrites the criterion to accept the absence. An Accepted risk may record an expiry and a reviewer, but the GAP remains until the capability lands. `Not applicable` and `False positive` still require the checklist amendment of §7.
- A reach check can be Core. In diff mode a reach check that matches the diff reports `GAP` non-blocking; it never forces "Needs changes before merge".

## 5. Severity, grading, release verdict, priorities

### 5.1 Severity scale

| Level | Meaning |
|-------|---------|
| critical | Exploitable vulnerability or secret/PII exposure; production outage or data loss/corruption on a core flow; legal non-compliance with direct liability. |
| high | Likely client/user-visible failure, missing essential control, significant degradation of a core flow (e.g. an unauthenticated business route, unbounded resource use reachable by anyone, a release pipeline that can publish an unverified artifact, an unindexed hot query path, a critical accessibility failure on a core flow). |
| medium | Real defect or best-practice gap with bounded impact or likelihood; maintainability risk with concrete cost. |
| low | Minor hygiene or polish; cheap improvement. |
| info | Observation or recommendation; no action required; never graded, never triaged. |

### 5.2 Grade per category

Points over CONFIRMED findings (after verification; DECIDED excluded): critical 10, high 5, medium 2, low 0.5, info 0.

| Grade | Rule |
|-------|------|
| 🐐 GOAT | 0 points, zero findings (info included) and zero `⚠️ UNVERIFIED` checks |
| 🏆 A | ≤ 2 points and no high/critical |
| ✅ B | ≤ 6 points and no critical |
| ⚠️ C | ≤ 12 points and no critical |
| 🟠 D | ≤ 25 points and at most 1 critical |
| ❌ F | otherwise (> 25 points or ≥ 2 critical) |

Append `⚠️ unverified` when more than 10 % of the category's checks are `⚠️ UNVERIFIED`; a category carrying that suffix is never 🐐 GOAT. `GAP` outcomes are excluded from the points and from the GOAT condition; they are measured by the platinum verdict below.

### 5.3 Release verdict, platinum readiness and priorities

- Release verdict: any confirmed critical → **Not ship-ready**; else any confirmed high → **Ship with follow-ups**; else **Ship-ready**. A partial run prefixes the verdict with `partial (n/N):`.
- Platinum readiness (packs with reach checks): **platinum-ready** only when the audited categories have zero `GAP` and every applicable reach check is `PASS`; otherwise the run reports `n gaps (P0 n · P1 n · P2 n · Polish n)`, using the check's default severity for the priority, plus `n unverified reach checks` when a reach check is `⚠️ UNVERIFIED`. A partial run prefixes it with `partial (n/N):`. Packs without reach checks omit this line and report no GAP outcomes.
- Roadmap priorities: P0 = critical, P1 = high, P2 = medium, Polish = low. Info findings appear only in their category section. GAPs use the same priority scale and are listed in the Platinum backlog, never in the conformance remediation roadmap.

## 6. Category index

Each check belongs to exactly one category. Diff triggers activate when a changed path matches them. The **Decision doc** column is part of the matching: a changed decision doc triggers every category mapped to it. Triggers may name paths that do not exist yet; they activate when such a file is added. Repository-specific decision-doc mapping, category boundaries and design triggers are appended by the audit pack layer below.

{{AUDIT_CATEGORY_INDEX}}

## 7. Decision-note protocol

**Location.** The category's mapped decision doc (first entry of the category's decision docs), inside a section `## GOAT audit decisions` that is always the **last H2** of the doc. The section is created with the first note, with this intro line:

`Recorded GOAT audit decisions. /goat-audit, final-reviewer and plan-writer honor these entries until their revisit condition is met.`

**New decision docs.** If a future decision needs a missing mapped doc, create it with an H1 title, one scope paragraph and the `## GOAT audit decisions` section, and register it in the `AGENTS.md` "Useful docs (`docs/`)" list — only when the agent's edit allowlist includes both files; otherwise stop and report the permission gap. Pack layers may define the expected title and scope for new docs.

**Entry template.**

```markdown
### [<CODE>-<SLUG>] <Short imperative title> — <Accepted risk | Not applicable | False positive> (YYYY-MM-DD)

- **Finding:** <one sentence, including the original evidence `file:line` or resource; for a 🔒 finding, a sanitized summary only — see §8>
- **Subject:** <normalized primary evidence path or resource key — the finding's fingerprint subject>
- **Decision:** <what was decided>
- **Rationale:** <why>
- **Revisit when:** <observable trigger or date>
- **Checklist change:** <the exact criterion rewrite, or the removal (existing check slugs stay unchanged); for an Accepted risk or False positive, also quote the original criterion so a met revisit condition restores it>
- **Recorded by:** /goat-audit (GOAT-AUDIT-YYYY-MM-DD) | orchestrator final review (<branch>)
```

**Kinds.** **Accepted risk** (valid finding consciously not fixed) · **Not applicable** (the check does not apply to this product; scope reason) · **False positive** (the finding was wrong; explain so the check is evaluated correctly next time).

**Checklist amendment.** A decision is history, never a permanent suppression: recording it also amends the checklist through the ready-to-apply patch the run hands off (`checklist-amendments.md` in the run workspace; the auditor stays read-only). Repository-specific amendments are applied in the consuming repository's `goat-rulebook/` overlay through its normal change cycle; shared amendments are reworked upstream in `antoinezanardi/goat-it-agents`. An **Accepted risk** amendment is scoped to the note's recorded subject(s): it encodes the accepted deviation scoped to those subjects by referencing the mapped decision doc's `## GOAT audit decisions` entry (for example "except the subject recorded as accepted risk at `<doc>:<line>`"), so the next run passes the accepted subject(s) only and keeps evaluating unaccepted subjects, which still FAIL when they violate the criterion; never rewrite a criterion so the whole check unconditionally passes. Until the amendment lands, the next run still reports the finding as `FAIL` with `decision recorded, checklist not yet amended — <doc>:<line>` instead of `DECIDED`. The note quotes the original criterion, because the rewritten criterion passes by design: if the entry's "Revisit when" condition is observably met, restore the original criterion (or reopen the recorded finding) before evaluating, then add `decision revisit triggered — <doc>:<line>` to the finding and re-decide it.

**Accepted risk** rewrites the criterion scoped to its recorded subject(s) so it encodes the accepted deviation for those subjects only and leaves unaccepted subjects evaluated against the original criterion; **False positive** rewrites the criterion so it encodes the corrected rule globally and passes on the next run. Both notes quote the original criterion so a met revisit condition restores it. **Not applicable** deletes the check (§4.2, §11) and marks the note's slug `(removed)`; remaining checks keep their slugs unchanged.

**Target: reach checks are never suppressed.** A decision note can record an Accepted risk, its reviewer and an expiry, but it cannot turn a reach check into `DECIDED` or rewrite the criterion to accept the absence: the GAP remains until the capability lands, and Accepted-risk subject scoping never suppresses a reach check. `Not applicable` and `False positive` follow the normal amendment path and require the maintainer's approval; a `Not applicable` note deletes the check and keeps its slug marked `(removed)`.

**Existing documented decisions are binding too** (cite `file:line`, outcome `DECIDED`). Auditors read every mapped decision doc **in full**, not only its GOAT section; the audit pack layer below lists the mapped docs and the documented decisions/limitations to honor.

## 8. Library verification and 🔒 sensitivity

- **Library verification.** A FAIL whose reasoning depends on a library's default, API or behavior is confirmed by `docs-fetcher` (one dispatch per library, parallel allowed) before it is reported; the finding cites the documentation URL. A check carrying `(verified: <library> <version>)` is re-verified when the installed version differs in major or minor. A refuted claim discards the finding and is logged in "Discarded false positives".
- **🔒 sensitive finding.** Mark a finding 🔒 when it describes (a) an exploitable weakness with a concrete attack path today, (b) exposure of a secret, credential or personal data, or (c) a missing or misconfigured control whose public write-up would give an attacker a usable roadmap. Hardening/hygiene items without a concrete exploit path stay public. Any category can produce a 🔒 finding. The maintainer can override the mark per finding during triage. Never publish 🔒 details in a public issue, comment, commit, published audit report or anything published to `goat-plans`. Reports containing any 🔒 finding or detail stay local/gitignored (withheld from `publish-docs`), or may be published only as a sanitized copy whose 🔒 findings are replaced by sanitized summaries citing the private advisory ID/link and containing no exploit path, secret, PII or vulnerable-path detail.

## 9. Finding formats

**Full report** (inside the category section):

```markdown
#### [SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD] Every business route is guarded by the audience API key — HIGH 🔒

- **Evidence:** `src/path/to/file.ts:12` — <quoted fact>; `src/other/file.ts:12`
- **Impact:** <concrete consequence for this product>
- **Remediation:** <concrete steps>
- **References:** [SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD] sources; <docs-fetcher URL when relevant>
- **Verification:** CONFIRMED by verifier <batch id> | ADJUSTED high → medium: <reason>
```

**Platinum gap** (inside the category section and the Platinum backlog, packs with reach checks):

```markdown
#### [OPS-NUMERIC-SLOS-OWNER-ERROR-BUDGET] Numeric SLOs — GAP (medium)

- **Evidence:** `docs/operations.md` — numeric SLOs are out of scope
- **Missing capability:** numeric SLIs/SLOs with an owner, an error budget and burn-rate alerts
- **Target:** state the targets and owner, derive alert thresholds, then re-run OPS-NUMERIC-SLOS-OWNER-ERROR-BUDGET
```

**Diff mode** (`final-reviewer`): `` `[SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD]` `file:line` — expected pattern (severity) ``. For Core `Diff: ✗` checks whose `Look` globs match a changed file, whose category is triggered and the check carries no `Look`, or whose `Src` references a changed decision document of a triggered category: `` ⚠️ `[SUP-FULL-DEPENDENCY-AUDIT-HIGH-CLEAN]` `package.json` — verify in next /goat-audit (requires command) ``. A reach check that matches reports `` GAP `[OPS-ERROR-TRACKER-5XX-ALERTS-PRIVACY-ALLOWLIST]` — <capability> `` and never blocks.

## 10. Diff-mode procedure (final-reviewer)

1. List changed paths (commit range, or `git status` + `git diff HEAD` when no commits exist).
2. Match paths against the diff triggers **and the decision-doc column** (§6) → triggered categories; always state them in the report. Also detect changed import lines (`git diff -U0 <range> | grep -E '^[+-][^+-].*(import|from)'`) and trigger the architecture category when any exist and the pack's index says so.
3. For each triggered category: read only the sections that contain in-scope checks (use the reference's `## Contents` and the `Look` globs), then read the mapped decision doc **in full** (iron rule (e)), applying its `## GOAT audit decisions` section and documented decisions.
4. Evaluate the **Core** `Diff: ✓` checks **whose `Look` globs match a changed path**, plus the category-wide Core `Diff: ✓` checks that carry no `Look`, against the changed files and the code directly affected inside them. **Decision-document trigger:** when a changed path is one of a triggered category's mapped decision documents, also evaluate that category's **Core** `Diff: ✓` checks whose `Src` references that changed decision document (e.g. `project: docs/security.md[ §n]`) against the repository files their `Look`/`Src` targets and directly affected code, even when their `Look` globs do not match a changed path; state in the report that this policy-triggered evaluation occurred. For Core `Diff: ✗` checks whose `Look` globs match a changed file, whose category is triggered and the check carries no `Look`, or whose `Src` references a changed decision document of a triggered category, emit a non-blocking ⚠️ "verify in next /goat-audit". Non-Core checks are not evaluated in diff mode. A Core `Target: reach` check reports GAP, never FAIL, and never blocks.
5. Library-behavior claims → `docs-fetcher` (§8).
6. TEST in diff mode applies only its strategy checks; the pack layer below states how they are identified. Per-file spec and step conventions stay with `audit/unit-tests.md` / `audit/acceptance-tests.md` and the final-reviewer review.
7. Static analysis only; never run builds, tests or servers.
8. Map severities: critical → Critical, high → Important, medium/low/info → Minor. Only Critical and Important force "Needs changes before merge".

## 11. Maintaining the checklists

- Adding a check: allocate a new unique slug within the category, all fields, a fetched source (never training data), `Look` globs that exist; mark it Core only under §4.4 and `Target: reach` only under §4.5.
- Marking Core: a check loses the mark when it no longer gates a change; every change to a mark updates the category index's `Core` column in the same change.
- Marking Target: `reach` is reserved for a platinum capability whose absence is a GAP, never for a conformance rule; every change to the mark updates the index's `Reach` column and the total in §6.
- Version-dependent checks: a `(verified: <library> <x.y[.z]>)` criterion is re-verified on a major or minor bump, and a changed default rewrites the criterion in the same change. Exact patch/minor values belong in `(verified: …)` metadata or the decision doc, never inside a durable pass criterion.
- Removing or merging a check: delete its line entirely; its slug is never reused or reassigned, remaining checks keep their slugs unchanged and references to them stay valid without ID updates. A decision note attached to a removed check keeps its retired slug marked `(removed)`.
- Applying a decision note: an Accepted-risk note rewrites the criterion scoped to its recorded subject(s) so it encodes the accepted deviation for those subjects only via the mapped decision doc's `## GOAT audit decisions` entry (for example "except the subject recorded as accepted risk at `<doc>:<line>`"), keeping unaccepted subjects failing when they violate the criterion; a False-positive note corrects the rule globally; both quote the original criterion so a met revisit condition restores that text instead of re-evaluating the rewritten one; a Not-applicable note deletes the check (§4.2) and leaves the remaining checks' slugs unchanged. The note keeps its slug, and a deleted check's note carries `(removed)` after it so the pack's maintenance checks do not treat it as active. A reach check is never suppressed by a decision note: the GAP remains until the capability lands.
- Rewriting a check: rewrite the criterion in place; its slug is unchanged and never reallocated. When a decision note is attached to the old criterion, the next run reports `decision revisit triggered — <doc>:<line>` so the maintainer re-decides it.
- Every `/goat-audit` run reports stale `Look` hints and dead source links through the pack's maintenance checks when it defines them.
- Checklist amendments are applied in the consuming repository's `goat-rulebook/` overlay when repository-specific, or upstream in `antoinezanardi/goat-it-agents/goat-rulebook/` when shared. Never edit `.opencode/goat-rulebook/**` directly.
- Besides the criteria above, every pack is written and reviewed against the strict authoring standard for pack manifests, criteria scope, aims, boundaries, evidence feasibility, Core calibration and canonical naming hygiene; a pack is accepted only after the authoring checklist passes.
