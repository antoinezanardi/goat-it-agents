# GOAT audit triage and artifact flow

This file defines how confirmed GOAT-audit findings become GitHub issues, private advisories, comments or decision notes. The interaction contract (one question per finding, Review Point Card, `Elaborate`, risk acknowledgement, close-out summary) is in `triage.md`; the decision-note protocol is in `audit/index.md` §7. Repository-specific mappings are appended by the audit pack layer below; repository identity and access come from the caller/agent context and `git-operator`.

## 1. Preconditions and ordering

- Verify read-only preconditions before triage: authentication and repository access; the ability to create issues/labels is handled by `git-operator`; when the maintainer lacks admin/security-manager rights, 🔒 findings can only be skipped or decided (state the limitation).
- Ensure the `🐐 goat-audit` label exists: if missing, dispatch `git-operator` `{ "operation": "create-label", "repository": "<owner/repo>", "name": "🐐 goat-audit", "color": "D4A72C", "description": "Created from a GOAT audit finding" }`. Never create labels directly with `gh`.
- Triage order: **critical → high → medium → low**; within a severity, follow the category order of `audit/index.md`. `info` findings are never triaged.
- After all conformance findings, triage every `GAP` using its check's default severity as priority; a GAP becomes a public feature/performance issue and is never closed by a decision note. Packs without reach checks have no GAP findings.
- Resume behavior: the report §10 follow-up log is authoritative. In `triage` mode skip findings whose §10 follow-up row records a decision other than `pending` or `skipped`; read Appendix B `decision` only when the §10 row is missing (see §6 for a legacy subject-less §10 row; so a finding deferred with "Skip (decide later)" is offered again on the next resume).
- Progress display: every triage question header carries the running progress (`n/N · k left`); every artifact creation/decision prints a one-line progress report in chat (finding ID, artifact link or number, `n/N handled, k left`).

## 2. Per-finding preparation and duplicate search

- Read-only duplicate search per finding (when inspection is allowed) or rely on `git-operator`'s dedup search:
  - search open issues labeled `🐐 goat-audit` for the finding ID, then by 3–5 keywords;
  - for 🔒 findings also scan draft advisories for the finding ID.
- **Standing duplicate rule:** when the maintainer states duplicates should be commented without asking, apply it only to a non-🔒 finding whose duplicate search matched an open issue covering the **same finding** — matching subject and root cause verified against the issue evidence; a shared check ID alone is not sufficient, and is not required when subject and root cause match across categories — verified before commenting or marking handled. A match failing that check is not auto-commented and falls back to the normal per-finding question.
- Write issue/body/comment payload files with the `write` tool under the run workspace (`issues/<ID>.md`, `advisories/<ID>.json`); never use unquoted shell heredocs. All GitHub mutations go through `git-operator` structured operations:
  - `create-label`, `create-issue`, `comment-issue`, `update-issue`, `close-issue`, `create-draft-advisory`, `publish-docs`.
  - The auditor never runs `gh issue create`, `gh api -X POST`, `gh label create` or any other mutating command itself.

## 3. Per-finding question and options

Ask one question per finding by default, showing: ID, title, severity, 🔒 mark, a 2–3 line evidence summary, the proposed artifact (public issue title with type/scope + labels, or private draft advisory), and duplicate matches. Tailor options to the finding:

- **Create** — public issue for a public finding, private draft advisory for a 🔒 finding (recommended default when public issue is appropriate);
- **Create as draft advisory** — available for any finding when the maintainer prefers a private channel;
- **Create as public issue** — only when the finding is not 🔒;
- **Comment on #N** — only when a duplicate covers the same finding (matching subject and root cause verified against the issue evidence; a shared check ID alone is not sufficient, and is not required across categories) and the finding is not 🔒;
- **Clear the 🔒 mark, then publish** — only when the maintainer states why publication is safe; record the override and the new `private` value in the report, then re-offer the public options;
- **Push back — Accepted risk**;
- **Deny — False positive / Not applicable**;
- **Skip (decide later)**;
- **Stop triage here** — resumable later with `/goat-audit triage`.

Rules:

- Every question includes an `Elaborate` option and follows the `AGENTS.md` §4 contract.
- **Batching (opt-in):** the maintainer may request batches (`triage --batch 5`/`--batch 10`, or ask during the run). Batch mode is an opt-in sequencing convenience only: for each finding present its own full Review Point Card, its own single-point `question`, tailored decision options and `Elaborate` option per the shared interaction contract (`triage.md`); resolve duplicate groups first so members share one artifact and one decision while each still gets its own §10/Appendix B row; never batch a 🔒 finding with public findings. Default remains one question per finding.

## 4. Artifact creation (all via `git-operator`)

### Public issue

1. Determine the template mapping:
   - `fix`/defect findings → `bug_report` template;
   - improvements (`feat`, `perf`, `refactor`, `test`, `docs`, `ci`, `chore`) and `GAP` → `feature_request` template;
   - repositories without issue templates → standard Goat It issue payload fallback (no template); `git-operator` always reads the target repository's templates and validates/renders compliance, falling back to the standard payload only when none exist.
2. Build structured fields mapped from the finding and write them to `docs/audits/.work/<report>/issues/<ID>.md` (and/or structured `fields`):
   - Description/Problem (finding statement, self-contained: the report is local and gitignored);
   - evidence/steps (`file:line`, command output, artifact excerpt);
   - Expected = the check's pass criterion;
   - Actual = the observed failure;
   - endpoint/area from the pack/template mapping when applicable;
   - Proposed solution = remediation requirement;
   - GOAT metadata: finding ID, category, severity, report name, 🔒 no;
   - fallback body sections: Context, Impact, Proposed fix, Acceptance criteria, GOAT finding, References (see `audit/templates/triage-templates.md`).
3. Title: template-declared prefix handled by `git-operator` plus a lowercase imperative `type(scope): subject` with no trailing period; scope = domain when sensible. Never depend on the local report link in the issue body; cite repository paths and evidence inline. Use only `doc:line` paths/URLs when the issue is public; sanitize all public content (no 🔒 detail, exploit path, secret or personal data).
4. Labels: template labels + type label + `🐐 goat-audit`. Type mapping (title prefix → label): `fix` → `🐛 bug` · `feat` → `🚀 feature` · `perf` → `⚡️ perf` · `refactor` → `🔩 refactor` · `test` → `✅ test` · `docs` → `📖 docs` · `ci` → `🔁 ci` · `chore` → `🧹 chore`.
5. Dispatch `git-operator` operation `create-issue` with `{ repository, template, title, fields/body, labels }`. `git-operator` reads target templates, validates compliance, performs dedup search and creates the issue under ask permission. Record the returned issue number/URL; if it reports a duplicate, apply the comment-on-duplicate flow.

### Duplicate comment

Dispatch `git-operator` operation `comment-issue` with `{ repository, issue, body }` where `body` cites the same finding, evidence summary and decision context without secrets or 🔒 details; record the comment URL.

### Private draft advisory

For a 🔒 finding, write the payload JSON to `docs/audits/.work/<report>/advisories/<ID>.json` using `audit/templates/triage-templates.md` (summary, description with Context/Impact/Proposed fix/Acceptance criteria/References, severity, vulnerabilities, cwe_ids when known). Dispatch `git-operator` operation `create-draft-advisory` with `{ repository, inputPath }`. It creates a **private draft advisory only** and never publishes it. Record the returned advisory ID and URL. 🔒 details never appear in a public issue, comment, decision note, commit, published audit report or anything published to `goat-plans`.

### Issue update/close

When an existing issue must be updated or closed (duplicate resolved, superseded), dispatch `git-operator` `update-issue` or `close-issue` with explicit fields and body; never edit issues directly.

## 5. Push back / Deny follow-up and decision notes

1. On **Push back (Accepted risk)** or **Deny (False positive / Not applicable)** ask **one** follow-up question (with `Elaborate` option) for: decision kind when not already chosen, rationale, the `Revisit when` trigger (observable condition/date) and the checklist change (criterion rewrite or removal; existing check slugs stay unchanged). When the kind is **Accepted risk**, also record the finding's fingerprint subject (normalized primary evidence path or resource key) and require the checklist change to be scoped to that subject so unaccepted subjects stay FAIL.
2. Append the decision note to the mapped decision doc (`audit/index.md` §7) inside its trailing `## GOAT audit decisions` section. When the mapped doc does not exist, create it with its H1 title, one scope paragraph and the section, and register it in `AGENTS.md` "Useful docs (`docs/`)" — only when both files are on the agent's edit allowlist; otherwise stop and report the permission gap.
3. Write the ready-to-apply checklist amendment proposal to `docs/audits/.work/<report>/checklist-amendments.md` (never apply it; `audit/templates/triage-templates.md` has the format). Repository-specific amendments belong in the consuming repository's `goat-rulebook/` overlay; amendments to shared rules are reworked upstream in `antoinezanardi/goat-it-agents/goat-rulebook/`.
4. Never write 🔒 detail into a tracked decision note; use a sanitized summary and cite the local report/private advisory.

## 6. Follow-up log, Appendix B and resumability

- After **every** decision append a row to the report's §10 GitHub follow-up log immediately (`audit/templates/triage-templates.md`); it is the authoritative triage log for resumability. Record the finding ID and its subject/fingerprint subject (normalized primary evidence path or resource key matching Appendix B `fingerprint`) in the row.
- Update the Appendix B item's `decision` and `artifact` fields in the same edit for batches of ≤ 5 findings; for larger runs reconcile Appendix B in one bulk pass at the end of triage and state in §10 that §10 is authoritative until then.
- `triage` mode reads §10 first and matches the finding by check ID + subject/fingerprint from its §10 follow-up row; Appendix B is read only when the matching §10 row is missing. When a legacy §10 row carries no subject, match by check ID only when unambiguous; otherwise consult Appendix B.
- Allowed working-tree diffs during the audit remain: report/run workspace under `docs/audits/**` (gitignored), appends to mapped decision docs and `AGENTS.md` (new doc registration), and expected generated artifacts from evidence commands. Any other difference is reported as a violation.

## 7. Finish handoff

- Publish the audit report to `goat-plans` through `git-operator` operation `publish-docs` with only the report paths under `docs/audits/**`; never publish the gitignored run workspace unless explicitly requested. Before calling `publish-docs`, check the report for 🔒 markers: if the report contains any 🔒 finding or detail, do not publish the raw report — withhold it and report that it stays local/gitignored. If publication is required, create a sanitized copy under `docs/audits/**` replacing each 🔒 finding with a sanitized summary citing the private advisory ID/link and containing no exploit detail, secret, PII or vulnerable-path detail, and publish only that copy. Record the withheld or sanitized status in the handoff.
- Report to the maintainer: report path and verdict/scorecard summary, artifact counts/links, decision notes left uncommitted for the normal commit cycle, checklist amendment proposals pending in the run workspace, fixes that must go through the normal orchestrator cycle (never applied by the auditor), any permission denial or unavailable evidence tier, and the `## Friction log` per `AGENTS.md` §8.
- The repository audit pack layer appended below may add repository-specific labels, template mappings, packaging metadata rules or triage notes.
