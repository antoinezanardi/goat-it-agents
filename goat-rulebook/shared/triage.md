# Triage interaction contract

This file defines the universal contract for presenting findings to the maintainer and collecting one explicit decision per finding. It applies to every finding-triaging flow: orchestrator triage of final-reviewer findings, receiving-code-review triage of review/CI/Sonar feedback, GOAT-audit triage and any other agent seeking a decision on a finding. Audit-specific artifact creation rules (public issue, private advisory, decision note) live in `audit/triage.md`; the interaction rules here apply everywhere.

## 1. Preparation before any question

- **Collect everything first.** Build the complete finding list before triage starts; never begin triage while collection is incomplete. An unavailable source is recorded as `not collected — reason`, never silently skipped.
- **Stable IDs.** Assign a stable ID to every point (point IDs such as `P1…Pn`, or audit check IDs such as `[SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD]`). Merge exact duplicates under one ID keeping all source references; keep distinct claims separate.
- **Verify every claim against the codebase.** Read the cited files/lines and surrounding code, imports, types, callers, tests and docs with read-only tools. Never trust a reviewer's report without reading the code. Library, framework, API or tool behavior claims are verified through `docs-fetcher`/Context7 (one library or tool per dispatch), never training data; otherwise mark `⚠️ UNVERIFIED`.
- **Evaluate in context.** Judge against `AGENTS.md`, `docs/architecture.md`, the Goat Rulebook, existing tests/callers/compatibility, YAGNI and binding GOAT/decision notes. Assign a verdict:
  - **✅ Agreed — valid**
  - **⚠️ Partially right** (state valid and invalid parts)
  - **❌ Disagreed — wrong** (counter-evidence; also covers already addressed, out of scope, YAGNI)
- **Prepare the decision material.** For Agreed/Partially right, define the fix strategy: What changes / Where / How / How checked / Risks & side effects. For Disagreed, prepare counter-evidence and an alternative if any. Add newly surfaced issues (pre-existing defects, GOAT/rulebook observations, doc drift) as new numbered points with verdicts and fix strategies.
- **Clarify genuine ambiguity first.** If an item is unclear, ambiguous, incomplete or contradictory, ask the user via `question` (with `Elaborate`) before assigning verdicts where needed — never guess.

## 2. Compact triage list first

Before asking any question, output the complete compact triage list: source, verdict counts (✅ / ⚠️ / ❌ / blocked), and a table:

```md
| ID | Point (plain words) | Source/severity | Verdict | Recommendation | Blocking? |
|---|---|---|---|---|---|
```

- Stable IDs; order `Critical`/blocking first, then `Important`, `Minor`, then observations.
- Plain-language descriptions: a reader must understand each point without unexplained jargon.

## 3. Per-point Review Point Card

Then present **one point at a time**, never batched, and never advance until the current point is decided. **Every finding is triaged individually — including Minor points and tiny/small fixes.** Every point gets a full Review Point Card:

- **ID & plain title**
- **Source** (reviewer/thread/CI/Sonar/audit link)
- **Reviewer's point (plain words)** — complete restatement; include the original quote when short
- **Where it is:** `file:line` — short current code snippet
- **What the code does today:** plain explanation of current behavior, defining technical terms
- **Why it matters if true:** concrete impact and who/what is affected
- **Verification:** ✅ / ⚠️ / ❌ + evidence (`file:line`, command output, fetched source)
- **My verdict:** Agreed / Partially right / Disagreed + plain-language reason
- **Proposed fix** (Agreed/Partially right):
  - **What changes**
  - **Where** (all files/areas)
  - **How** (numbered simple steps + before/after snippet or diff sketch)
  - **How we check it** (tests/checks + expected result)
  - **Risks / side effects**
- **If Disagreed:** counter-evidence, why wrong for this codebase, alternative if any
- **Decision needed from you:** options + recommendation + consequences

## 4. Question rules

Immediately ask one `question` tool call for that single point only, with tailored options:

- **Agreed:** `Fix (recommended)` · `Skip (accept risk)` · `Elaborate`
- **Partially right:** `Fix the valid part (recommended)` · `Skip (accept risk)` · `Push back` · `Elaborate`
- **Disagreed:** `Push back (recommended)` · `Fix anyway` · `Skip (accept risk)` · `Elaborate`

Rules:

- Option labels state the plain consequence; include a recommendation when possible.
- Every question includes an `Elaborate` option and follows the `AGENTS.md` §4 contract: when selected, never treat it as an answer or approval, never advance and never change or drop the original options — reformulate the same point in simpler terms with more context (why it matters, option consequences, concrete scenario/example, supporting evidence and pros/cons), then re-ask the same question with the same options plus `Elaborate`. Repeatable.
- **Risk acknowledgement:** skipping a `Critical` issue, a security finding, or a tagged checklist/GOAT violation requires an explicit risk-acknowledgement follow-up question.
- **GOAT decision notes:** a high/critical GOAT push-back requires one follow-up question for decision kind (`Accepted risk` / `Not applicable` / `False positive`), rationale and `Revisit when` trigger, following `audit/index.md` decision-note protocol. High/critical GOAT findings require a fix, a recorded artifact handoff (public issue, private draft advisory or duplicate comment with its link recorded), or a recorded push-back decision note; a skip-with-no-record option exists only for medium/low/info findings.
- Record the decision in the todo/triage state; optionally acknowledge briefly before moving to the next point.

## 5. Batch exception

Never batch by default. Only when an explicit repository/command option opts in (for example GOAT-audit `--batch 5|10`), keep the same full card, single-point question and `Elaborate` rules for each item inside the batch. Parent agents (`orchestrator`, `receiving-code-review`) never batch.

## 6. Decision summary and close-out ledger

- After all points, output the **decision summary**: ID → Fix / Fix valid part / Skip (risk accepted) / Push back; approved fixes list; waived/push-back list; decision notes to write.
- Maintain a complete close-out ledger for the session: every finding (including `Minor` and tiny fixes), review/audit finding, implementer concern/follow-up, newly surfaced issue, GOAT/rulebook observation, doc drift and decision note has an explicit recorded decision — **resolved**, **waived (explicit risk accepted)**, **pushed back (evidence)**, **already addressed/outdated**, or **filed as an artifact (issue, advisory or comment) with its link recorded**. An artifact handoff is neither a fix nor risk acceptance and requires recording the artifact reference/link in the ledger and follow-up log.
- Any open, ambiguous or newly surfaced entry re-enters the compact list + Review Point Card + single `question` flow; never dispatch fixes or the gatekeeper while any point is undecided.
- Approved fixes are delegated to `implementer`; commits/pushes/PRs/issues and other git/GitHub mutations go through `git-operator`; decision notes require maintainer approval; checklist amendment proposals are never auto-applied.
- Record any friction encountered in the `## Friction log` per `AGENTS.md` §9.
