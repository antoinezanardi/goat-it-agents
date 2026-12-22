# Triage and agent return templates

Copy-paste formats for `/goat-audit`: the explorer and verifier return contracts, the public issue body fallback, the private advisory payload, the decision note, the checklist amendment proposal and the follow-up log row.

**Kind:** triage and agent return templates, not a category checklist. **Read by:** `/goat-audit` only.

## Contents

- [Explorer return](#explorer-return)
- [Verifier return](#verifier-return)
- [Public issue body](#public-issue-body)
- [Private advisory payload](#private-advisory-payload)
- [Decision note](#decision-note)
- [Checklist amendment proposal](#checklist-amendment-proposal)
- [Follow-up log row](#follow-up-log-row)

## Explorer return

One `explore` subagent per category returns the complete category document inline; the conductor writes it to `categories/<CODE>.md` in the run workspace:

````markdown
# <CODE> — <Category> — results

Counts: PASS n · FAIL n · N/A n · UNVERIFIED n · DECIDED n

| ID | Outcome | Evidence or reason |
|----|---------|--------------------|
| [<CODE>-<SLUG>] | PASS | `src/path/to/file.ts:12` |
| [<CODE>-<SLUG>] | N/A | <reason the check does not apply> |

## Findings

<one block per FAIL in the report format of `audit/index.md` §9, without the Verification line>

## Needs docs

- [<CODE>-<SLUG>] needs-docs: <library> — <claim to verify>

## Stale Look hints

- [<CODE>-<SLUG>] `<glob>` matches nothing
````

Explorer prompt contract:

- Give it: the category code; paths of `.opencode/goat-rulebook/audit/index.md`, the category reference file (read **in full**), `decisions.md` and `evidence/INDEX.md`; the repository root.
- Rules: evaluate **every** check of the reference with an outcome and evidence; verify each `Look` glob still exists (missing → "Stale Look hints"); tag library-behavior claims `needs-docs: <library>`; never modify any file and never create scratch files anywhere (including `/tmp`); return the complete category document inline and reply with a separate summary line of ≤ 150 words (outcome counts).
- The conductor writes inline results to `categories/<CODE>.md`.

## Verifier return

One fresh `explore` verifier per batch of ≤ 8 FAIL findings of one category returns the complete verification document inline; the conductor writes it to `verification/<CODE>-<n>.md`. One line per finding:

````markdown
[<CODE>-<SLUG>] CONFIRMED
[<CODE>-<SLUG>] REFUTED: <reason with evidence path:line>
[<CODE>-<SLUG>] ADJUSTED: high → medium, <written justification>
[<CODE>-<SLUG>] DECIDED: <doc path>:<line>
````

Verifier prompt contract:

- Try to **refute** each finding; re-read every cited `file:line` and confirm the line exists (line number ≤ file length) and says what the finding claims; check the criterion really applies; check `decisions.md`; check the severity — a move from the checklist default needs a written justification inside the finding; without it, restore the default and record `ADJUSTED: <moved> → <default>, no written justification`.
- Outcome per finding: `CONFIRMED` · `REFUTED: <reason>` · `ADJUSTED: <from> → <to>, <reason>` (one level max) · `DECIDED: <doc>:<line>`.
- `DECIDED` applies only to documented decisions outside the `## GOAT audit decisions` sections; a GOAT entry never suppresses a finding — return `CONFIRMED` and annotate `decision recorded, checklist not yet amended — <doc>:<line>` (`audit/index.md` §7).
- Never modify any file; return the complete verification document inline.

## Public issue body

Written to `issues/<ID>.md` (or passed as structured fields) and created by `git-operator` `create-issue`, which selects and validates the target repository's issue template (`bug_report` for `fix`/defect findings; `feature_request` for improvements; standard Goat It issue payload fallback when the repository has no templates). The body is self-contained (never depends on the local gitignored report) and sanitized: no 🔒 detail, no exploitable attack path, no secret or personal data.

````markdown
## Context

GOAT audit `<report-name>` on `<branch>` @ `<short-sha>` — **[<ID>] <check title>** (<CATEGORY>, severity **<level>**).

<Finding statement.>

**Evidence**
- `<file:line>` — <fact>
- <command/artifact excerpt>

## Impact

<Concrete impact.>

## Proposed fix

- <step>

## Acceptance criteria

- [ ] <verifiable criterion derived from the check's pass criterion>
- [ ] The GOAT audit check [<ID>] passes.

## GOAT finding

- Finding ID: `[<ID>]` · Report: `GOAT-AUDIT-YYYY-MM-DD[-N]` (local and gitignored; do not link it)
- Category: `<CODE>` · Severity: `<level>` · 🔒: no

## References

- GOAT audit check [<ID>] — `.opencode/goat-rulebook/audit/references/<file>.md`
- <source URLs>
````

**Type mapping** (title prefix → label): `fix` → `🐛 bug` (defect) · `feat` → `🚀 feature` (missing capability) · `perf` → `⚡️ perf` · `refactor` → `🔩 refactor` · `test` → `✅ test` · `docs` → `📖 docs` · `ci` → `🔁 ci` · `chore` → `🧹 chore`. Title: lowercase imperative `type(scope): subject`, no trailing period; the target template prefix is applied/validated by `git-operator`. Labels: template labels + type label + `🐐 goat-audit`.

**Structured fields mapping (templates):** Description/Problem ← finding statement; evidence/steps ← `file:line` and command/artifact facts; Expected ← check pass criterion; Actual ← observed failure; endpoint/area ← repository/template mapping when applicable; Proposed solution ← remediation requirement; GOAT metadata ← ID/category/severity/report/🔒 flag.

## Private advisory payload

Written to `advisories/<ID>.json` for a 🔒 finding, then created privately through `git-operator` operation `create-draft-advisory` with `{ repository, inputPath }`. The advisory stays private and is never auto-published. Record the returned advisory ID and URL.

```json
{
  "summary": "<title>",
  "description": "<the same Context / Impact / Proposed fix / Acceptance criteria / References sections as the issue body, in Markdown, including the affected repository path>",
  "severity": "critical|high|medium|low",
  "cve_id": null,
  "vulnerabilities": [
    {
      "package": { "ecosystem": "other", "name": "<repository-slug>" },
      "vulnerable_version_range": null,
      "patched_versions": null,
      "vulnerable_functions": null
    }
  ],
  "cwe_ids": ["CWE-79"]
}
```

Package rules:

- A finding in a published package uses that package's ecosystem/name (for example `"ecosystem": "npm"`, `"name": "<package name>"`, and its published `vulnerable_version_range`); `vulnerable_functions` names the exported function when one is affected.
- A runtime or repository finding uses `"ecosystem": "other"`, `"name": "<repository-slug>"`, `"vulnerable_version_range": null`; the affected repository path belongs in the description.
- Omit `cve_id` when no CVE is known (or send `null`); omit `cwe_ids` when no CWE applies.
- Repository pack layers may add repository-specific packaging metadata rules.

## Decision note

Appended to the mapped decision doc inside its trailing `## GOAT audit decisions` section (`audit/index.md` §7):

````markdown
### [<CODE>-<SLUG>] <short title> — Accepted risk (YYYY-MM-DD)

- **Finding:** <one sentence with the evidence `file:line` for a public finding; for a 🔒 finding, a sanitized summary only — the exploitable detail, the vulnerable path and the secret location stay in the gitignored report or the private advisory>.
- **Subject:** <fingerprint subject — normalized primary evidence path without line numbers, or a resource key, matching Appendix B of `full-audit-report.md`>.
- **Decision:** <what was decided>.
- **Rationale:** <why>.
- **Revisit when:** <observable trigger or date>.
- **Checklist change:** <the exact criterion rewrite, or the removal of the check and its retired slug; for an Accepted risk, the new criterion encodes the deviation scoped to the recorded subject(s) via the decision-doc entry (`<doc>:<line>`) and keeps unaccepted subjects failing, and, like a False positive, quotes the original criterion>.
- **Recorded by:** /goat-audit (GOAT-AUDIT-YYYY-MM-DD)
````

Kinds: **Accepted risk** · **Not applicable** · **False positive** (`audit/index.md` §7). A decision note is appended to a tracked document and never contains 🔒 detail. When the mapped decision doc does not exist yet, create it with its H1 title and one scope paragraph and register it in `AGENTS.md` "Useful docs (`docs/`)" — only when both files are on the agent's edit allowlist; otherwise stop and report the permission gap.

## Checklist amendment proposal

Written to `docs/audits/.work/<report>/checklist-amendments.md` — never applied by the auditor:

````markdown
## [<CODE>-<SLUG>] <short title> — <Accepted risk | Not applicable | False positive>

- **Decision doc:** `<doc path>:<line>`
- **Subject:** <fingerprint subject — the finding's normalized primary evidence path or resource key>
- **Scope:** repository overlay (`replace-check` or `remove-check` in `goat-rulebook/overlay.json` of the consuming repository) | upstream (`antoinezanardi/goat-it-agents/goat-rulebook/`)
- **Action:** rewrite criterion (Accepted risk: scoped to the recorded subject(s); False positive: corrected rule) | remove check and retire slug (Not applicable)
- **BEFORE (original criterion):**
  > <verbatim original criterion>
- **AFTER (new criterion or removal):**
  > <verbatim new criterion — for an Accepted risk, encode the deviation scoped to the recorded subject(s) by referencing the decision-doc entry (for example "except the subject recorded as accepted risk at `<doc>:<line>`") so unaccepted subjects still FAIL; or, for Not applicable, "removed — retire this slug (never renumber or reuse); update any retired decision-note marker to `(removed)`">
- **Structural checks:** check IDs unique slug format; no duplicates/renumbered IDs; Diff ✓ only with static evidence; sources resolve; Look globs exist; decision note keeps slug (mark `(removed)` when deleted)
````

## Follow-up log row

Appended to report §10 after every decision (this is what makes triage resumable; the five cells match the §10 columns Finding, Subject, Decision, Artifact / decision doc and Date; the Subject cell is the Appendix B `fingerprint` subject of `full-audit-report.md`; allowed decision values mirror Appendix B):

````markdown
| `[<ID>]` | `src/path/to/file.ts` | <issue/advisory/comment/accepted-risk/not-applicable/false-positive/skipped> | <#<n> / GHSA-xxxx-xxxx-xxxx / docs/path.md:<line> / null> | YYYY-MM-DD |
````

Also update the Appendix B item's `decision` and `artifact` fields in the same edit (bulk pass allowed for large batches; §10 remains authoritative until reconciled).

## Sources

- GitHub Docs — REST API endpoints for repository security advisories: https://docs.github.com/en/rest/security-advisories/repository-advisories (official documentation; advisory payload shape inherited from the existing Goat It audit contract).
- GitHub Docs — Creating a repository security advisory: https://docs.github.com/en/rest/security-advisories/repository-advisories#create-a-repository-security-advisory
