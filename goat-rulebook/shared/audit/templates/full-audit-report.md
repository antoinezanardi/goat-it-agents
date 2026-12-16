# Full audit report template

Skeleton of `docs/audits/GOAT-AUDIT-YYYY-MM-DD[-N].md`. Replace every `<…>` placeholder, keep the headings and their order, and never overwrite an existing report: the report lives in the gitignored `docs/audits/` workspace (it may list unfixed weaknesses). A report containing any 🔒 finding or detail is withheld from `publish-docs` (it stays local and gitignored) or published only as a sanitized copy that replaces each 🔒 finding with a sanitized summary citing the private advisory or link and contains no exploit path, secret or PII detail. Reports without 🔒 findings are published to `goat-plans` through `git-operator` when appropriate.

**Kind:** report skeleton, not a category checklist. **Read by:** `/goat-audit` only. **Decision docs:** the mapped decision docs declared by the repository audit pack.

## Template

````markdown
# <Repository name> — GOAT Audit — YYYY-MM-DD[-N]

> **Date:** YYYY-MM-DD · **Branch / commit:** `<branch>` @ `<short-sha>` · **Working tree:** clean | <n> uncommitted entries
> **Scope:** full (<N>/<N>) | partial (<n>/<N>): <codes> · **Method:** <n> category explorers, <n> verifiers, <n> docs-fetcher dispatches
> **Tiers:** T1 ✓ · T2 ✓/✗/skipped · T3 acceptance ✓/✗/skipped · local runtime ✓/✗/skipped · live ✓/✗/skipped
> **Tools:** <runtime> `<x.y.z>` · <package manager> `<x.y.z>` · gh `<x.y.z>`
> **Previous audit:** <report name or "none">

## 0. Verdict

<One paragraph: what the audit covered, the state of the product, the dominant risk theme.>

**Release verdict:** Ship-ready | Ship with follow-ups | Not ship-ready (prefixed `partial (<n>/<N>):` when the run covered a subset)

**Platinum readiness:** platinum-ready | n gaps (P0 n · P1 n · P2 n · Polish n) *(only when the repository pack defines `Target: reach` checks; prefixed `partial (<n>/<N>):` for a partial run)*

### Global scorecard

| Code | Category | Grade | Critical | High | Medium | Low | Info | GAP | Unverified | Comment |
|------|----------|-------|----------|------|--------|-----|------|-----|------------|---------|
| <CODE> | <Category name> | <🐐 GOAT / 🏆 A / ✅ B / ⚠️ C / 🟠 D / ❌ F[ ⚠️ unverified]> | n | n | n | n | n | n | n | <one line> |

<One row per category in the category order of `audit/index.md`. A category outside the run scope keeps its row with `— not audited` in the Grade cell and `—` in every count cell. Omit the `GAP` column and the Platinum readiness line when the pack defines no `Target: reach` checks.>

> **Grades:** 🐐 GOAT = 0 points, no finding of any severity and nothing unverified · 🏆 A · ✅ B · ⚠️ C · 🟠 D · ❌ F · `— not audited` for a category outside the run scope. The `GAP` column counts `Target: reach` capabilities that are absent; GAPs do not change the grade and are listed in the Platinum backlog.

## 1. Top findings (P0 and P1)

<Findings ordered by severity then category, each with its `[ID]` link to §4.>

## 2. Remediation roadmap

### P0 — critical
- `[ID]` <one line>

### P1 — high
- `[ID]` <one line>

### P2 — medium
- `[ID]` <one line>

### Polish — low
- `[ID]` <one line>

### Platinum gaps — Target: reach
- `[ID]` <missing capability> — P0 | P1 | P2 | Polish · <evidence>

*(Include the Platinum gaps subsection only when the pack defines `Target: reach` checks and at least one GAP exists.)*

## 3. Changes since last audit

- **Resolved:** `[ID]` <title> (was FAIL on YYYY-MM-DD)
- **Still open:** `[ID]` <title>
- **New:** `[ID]` <title>
- **Regressed:** `[ID]` <title> (PASS or Resolved in <report>)
- **Newly decided:** `[ID]` <title> → <doc>:<line>
- **Still a gap:** `[ID]` <missing capability>
- **Closed gap:** `[ID]` <capability that now passes>

<On the first run: "First GOAT audit." On a partial run, state that the delta covers the audited categories only. A previous finding absent from the current findings index is Resolved only when its check's current outcome is PASS or N/A; when the check's current outcome is ⚠️ UNVERIFIED, report it under Still open annotated unverified, never as Resolved. Omit gap statuses when the pack has no reach checks.>

## 4. Findings by category

### 4.<x> <CODE> — <Category> — <grade icon + letter>

<Counts line: PASS n · FAIL n · N/A n · GAP n · UNVERIFIED n · DECIDED n, then finding blocks in the `audit/index.md` §9 format, then the N/A, GAP, unverified and decided lists with reasons. One H3 per category in category order; a category outside the run scope keeps its scorecard row and states "Not audited in this run." here.>

## 5. Strengths

- <Concrete practice worth preserving, with evidence.>

## 6. Honored decisions

<Documented decisions honored as DECIDED. A GOAT decision note whose checklist amendment already landed no longer appears here: the rewritten criterion passes on its own and the note stays in the doc as history.>

| Check | Subject | Decision | Doc |
|-------|---------|----------|-----|
| `[ID]` | `<path or resource>` | Accepted risk / Not applicable / False positive | `docs/…md:<line>` |

## 7. Discarded false positives

| Check | Claim | Why it was refuted |
|-------|-------|--------------------|
| `[ID]` | <claim> | <verification source> |

## 8. Unverified checks

| Check | Why | How to verify |
|-------|-----|---------------|
| `[ID]` | Tier 3 skipped / probe unavailable | <command or manual step> |

## 9. Measured data

- **Build:** `<command>` — <exit code, duration, warnings> (`evidence/<file>`)
- **Artifact inventory:** `<command>` — <file count, largest files, unexpected artifacts> (`evidence/<file>`)
- **Secrets scan:** `<command>` — <exit code, findings> (`evidence/<file>`)
- **Lint and typecheck:** `<commands>` — <exit codes, counts> (`evidence/<file>`)
- **Coverage:** <statements/branches/functions/lines> (`evidence/<file>`)
- **Mutation:** <score, survivors, incremental-state change> (`evidence/<file>`) *(when applicable)*
- **Acceptance:** <scenarios passed/failed/skipped, duration, or "not run"> (`evidence/<file>`)
- **Runtime probes:** <notable headers/scores/deviations, per probe tier> (`evidence/<file>`)
- **Live headers:** <production/staging summary or "not probed">

## 10. GitHub follow-up log

This table is authoritative for triage resumability; Appendix B mirrors it. The `Subject` column matches the subject part of Appendix B's `fingerprint` (normalized primary evidence path without line numbers, or a resource key).

| Finding | Subject | Decision | Artifact / decision doc | Date |
|---------|---------|----------|------------------------|------|
| `[<ID>]` | `src/path/to/file.ts` | issue / advisory / comment / accepted-risk / not-applicable / false-positive / skipped | `#612` · `GHSA-xxxx-xxxx-xxxx` · `docs/security.md:80` · `null` | YYYY-MM-DD |

## Appendix A — Check status matrix

### <CODE>
- PASS: `[<CODE>-<SLUG>]`, …
- FAIL: `[<CODE>-<SLUG>]`, …
- N/A: `[<CODE>-<SLUG>]` (<reason>)
- GAP: `[<CODE>-<SLUG>]` (<missing capability>) *(packs with reach checks only)*
- UNVERIFIED: `[<CODE>-<SLUG>]` (<reason>)
- DECIDED: `[<CODE>-<SLUG>]` (`docs/…md:<line>`)

<One block per audited category, in category order of `audit/index.md`. Every check of every audited reference appears exactly once.>

## Appendix B — Findings index (machine-readable)

```json
[
  {
    "id": "SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD",
    "fingerprint": "SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD::src/path/to/file.ts",
    "title": "Every business route is guarded by the audience API key",
    "severity": "high",
    "status": "confirmed",
    "private": true,
    "decision": "advisory",
    "artifact": "GHSA-xxxx-xxxx-xxxx",
    "duplicate_of": null
  }
]
```

### Field rules

- `id` — the stable semantic slug check ID `[<CODE>-<SLUG>]` (stored without brackets in this JSON); a finding keeps the slug of the check it violates.
- `fingerprint` — `<ID>::<subject>`; `<ID>` is the stable semantic slug check ID, so the fingerprint remains stable across audits because slugs are permanent and never reused. The subject is the normalized primary evidence path without line numbers (repo-relative) or a resource key (`gh:rulesets`, `live:production:/health`, `artifact:dist/main.js`).
- `title` — the check title, or a shorter subject when the finding is narrower than the check.
- `severity` — `critical` | `high` | `medium` | `low` | `info`. Info findings are indexed but never triaged.
- `status` — `confirmed` | `gap` | `decided` | `discarded`.
- `private` — `true` when the finding carries 🔒. A 🔒 finding never pairs with `decision: issue` or `comment`; only `advisory`, `accepted-risk`, `not-applicable`, `false-positive`, `skipped` or `pending` are valid, and public handling requires the maintainer to clear the mark first.
- `decision` — `issue` | `advisory` | `comment` | `accepted-risk` | `not-applicable` | `false-positive` | `skipped` | `pending`. A high or critical GOAT finding ends in a fix (with its documented fix path), a recorded artifact handoff (`issue`/`advisory`/`comment` with an artifact link), or a recorded push-back decision note (`accepted-risk`/`not-applicable`/`false-positive`); `pending` or `skipped` without a recorded artifact is limited to medium, low and info findings. A `gap` uses `issue` (feature or performance) or `skipped`; it never uses a decision note.
- `artifact` — `#612` | `GHSA-xxxx-xxxx-xxxx` | `docs/security.md:80` | `null`.
- `duplicate_of` — `null`, or the ID of the finding that reports the same evidence path and root cause in another category. Resolve the group before creating any artifact: one artifact is created for a duplicate group and the same artifact is recorded on every member.
- Delta computation against the previous report compares fingerprints: **Resolved** (was FAIL, now PASS/N/A), **Still open**, **New**, **Regressed** (Resolved in an earlier report or PASS previously, now FAIL), **Newly decided** (now DECIDED), **Still a gap** (was GAP, still GAP), **Closed gap** (was GAP, now PASS). A previous finding's fingerprint absent from the current findings index is **Resolved** only when the check's current outcome is `PASS` or `N/A`; when the current check outcome is `⚠️ UNVERIFIED`, report it under **Still open** annotated unverified — never as Resolved. When comparing against an older report produced before slug check IDs, reconcile its findings by check title once before comparing fingerprints.
````

## Notes

- This template is repository-neutral; category rows and section H3 headings follow the category index generated in `audit/index.md` from the repository audit pack.
- If the repository pack includes `Target: reach` checks, keep the GAP column, Platinum readiness line, Platinum gaps subsection, GAP statuses and Appendix A GAP line; omit them for packs without reach checks.
- Never link the local gitignored report from public issues; the report is published only through `git-operator publish-docs` to `goat-plans` when appropriate. A report containing any 🔒 finding or detail is withheld from `publish-docs` (it stays local and gitignored) or published only as a sanitized copy that replaces each 🔒 finding with a sanitized summary citing the private advisory or link and contains no exploit path, secret or PII detail.
