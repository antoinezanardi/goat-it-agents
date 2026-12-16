# Review checklist

This checklist applies to every final review and to any review or fix evaluation that must honor repository rules. Repository-specific rules in the family and consumer-overlay layers appended below extend it; audit packs contribute only to audit files; recorded GOAT decisions in mapped decision docs remain binding.

## 1. Reviewer contract

- **Static, read-only review.** Use read tools and read-only shell/git inspection only. Never run the repository's quality gates — builds, tests, linters/static analysis, type checks where applicable, mutation/acceptance suites, scanners, Docker, repository scripts, deploys or remote/SSH commands — the gatekeeper owns execution.
- **Read before reviewing.** Read `docs/architecture.md` and the repository `AGENTS.md` before evaluating changed paths. Read the rulebook sections relevant to the changed files before applying them.
- **Full scope.** Unconditionally audit the working tree (`git status --short --untracked-files=all`, `git diff HEAD` for staged and unstaged changes) even when commits exist, plus the commit range when provided. Review every changed path — implementation, tests, configs, docs, companion files, imports, module registrations, aliases, framework-discovered paths and test placement — not only the primary production file.
- **Discrete findings.** Every issue is its own numbered, triageable point with severity (`Critical`, `Important`, `Minor`), rule tag or GOAT/check ID and `file:line`. Never merge, omit or silently fix small findings — even tiny fixes are triaged individually by the parent.
- **Evidence discipline.** Every ✅/❌ claim cites `file:line` or command output. A claim that cannot be proven is `⚠️ UNVERIFIED`, never asserted. Library, framework, API or tool behavior is verified through `docs-fetcher`/Context7 (one library or tool per dispatch), never training data.
- **Read-only boundary.** Never edit files, never mutate git/GitHub, and never bypass a permission denial. The reviewer returns a structured report to the parent; it does not call the `question` tool.

## 2. Scope and coverage

- **Spec coverage:** walk the spec (or stated intent) section by section; for every requirement cite where it is implemented as `file:line`, and flag unimplemented requirements as missing. Never invent requirements not stated in the spec/description or repository invariants.
- **Plan execution:** every plan task has corresponding changes matching its declared **Files** list (including parallel-wave tasks). Compare commits when a range is supplied and the working tree unconditionally. An incomplete task is flagged.
- **Cross-task consistency:** same concept = same name across files; producer and consumer types match; patterns are consistent across tasks; where localization exists, keys follow one naming convention.
- **Completeness:** nothing is silently dropped; all stated acceptance criteria are met.

## 3. Universal code quality

- **Single responsibility:** each file has one clear purpose.
- **Naming:** names describe what things do, not how; precise and consistent with neighboring code.
- **Types:** where the stack has type system, types are precise throughout; no `any` or unsafe assertions/casts without explicit justification in the stack layer.
- **Error handling:** errors are re-thrown with context, never swallowed; user-facing feedback uses the repository's UI/logger mechanism, never raw console output.
- **No dead code:** no unused imports, parameters, variables or unreachable branches.
- **Comments:** no explanatory or marker comments in source files; stack layers define the only allowed comment forms (for example justified lint-disable pairs and JSDoc on public surfaces). No `TODO` or commented-out code.
- **Companion discipline:** every created, edited or moved file has its required companions, registrations, aliases, module wiring, types/constants and tests in the correct locations.
- **Established patterns:** follow the repository's existing patterns and neighboring files; do not introduce rogue conventions.

## 4. Security and secrets

- No secrets, API keys, tokens, credentials, private keys or production data in code, config, tests, logs or fixtures.
- No `.env`/`.env.*` files tracked; env examples contain placeholders only.
- No hardcoded URLs, hosts or values that belong in configuration.
- Secret-scanning fixtures must not look like real secrets (`CHANGE_ME`, `*.invalid`, runtime-generated values); never add an allow-list or disable a guard to silence a finding.
- Never bypass a safety control, weaken a guard/threshold/test or hide a failure.

## 5. Configuration and documentation drift

- Changes to behavior, configuration, scripts, routes, environment variables, workflows or public contracts update every maintained guide that documents them (including security, operations, privacy and data-model guides where relevant).
- A new or changed agent capability/rule updates `AGENTS.md`, the affected `.opencode/` definition and the rulebook source together.
- **GOAT decision integrity:** a change that contradicts a documented decision updates the mapped decision doc; a new decision note exists only with explicit maintainer approval, following `audit/index.md` decision-note protocol.

## 6. Test-convention discipline

- **Unit-test trigger:** when the repository has a unit-test suite and the diff adds or modifies any unit-test spec, faketory, mock or test-setup registration, read `.opencode/goat-rulebook/audit/unit-tests.md` in full, classify each test file with its classification table, apply universal and per-type rule tags, honor "Established patterns — do NOT flag", and report every violation as `` `[tag]` `file:line` — expected pattern ``. Static analysis only; never execute tests. If the repository declares no unit-test suite in the consumer overlay, record the trigger as not applicable and skip this check.
- **Acceptance-test trigger:** when the repository has an acceptance-test suite and the diff adds or modifies anything under the acceptance-test tree or any `.feature` file, read `.opencode/goat-rulebook/audit/acceptance-tests.md` in full and apply the same discipline; report every violation with its tag and `file:line`. If the repository declares no acceptance-test suite in the consumer overlay, record the trigger as not applicable and skip this check.

## 7. GOAT audit diff mode (mandatory every review)

- Follow `.opencode/goat-rulebook/audit/index.md` diff-mode procedure: list changed paths; match them against category diff triggers **and the decision-doc column**, and state the triggered categories in the report.
- For each triggered category, read only the sections containing in-scope checks (using `## Contents` and `Look` globs), then read the mapped decision doc in full, including its `## GOAT audit decisions` section and documented decisions.
- Evaluate the **Core** `Diff: ✓` checks whose `Look` globs match a changed path, plus category-wide Core `Diff: ✓` checks with no `Look`, against the changed files and directly affected code. When a changed path is one of a triggered category's mapped decision documents, also evaluate that category's Core `Diff: ✓` checks whose `Src` references that changed decision document (e.g. `project: docs/security.md[ §n]`) against the repository files their `Look`/`Src` targets and directly affected code, even when their `Look` globs do not match a changed path; state in the report that this policy-triggered evaluation occurred. For Core `Diff: ✗` checks whose `Look` matches a changed file, whose category is triggered and the check carries no `Look`, or whose `Src` references a changed decision document of a triggered category, emit a non-blocking ⚠️ "verify in next /goat-audit". Do not evaluate non-Core checks in diff mode.
- Honor decision notes and documented decisions (`DECIDED` findings are not reported; a met revisit trigger is reported as `decision revisit triggered — <doc>:<line>`). TEST in diff mode applies only its strategy checks; per-file test conventions stay in `audit/unit-tests.md` / `audit/acceptance-tests.md`.
- Severity mapping: critical → Critical, high → Important, medium/low/info → Minor. Only Critical and Important GOAT findings force "Needs changes before merge". Report findings as `` `[ID]` `file:line` — expected pattern (severity) ``.

## 8. Ignored paths

- By default nothing is ignored in review. Only paths explicitly listed under repository-specific rules appended below (consumer overlay) in an **Ignored paths** section are excluded.
- Build, coverage and tracked incremental test artifacts produced by tools are expected side effects; never ask to revert them with destructive git commands and never hand-edit generated output.

## 9. Verdict gate

- **Hard verdict gate:** the assessment MUST be `Needs changes before merge` if ANY of the following holds:
  - one or more `Critical` review issues;
  - an unimplemented spec/description requirement;
  - a security finding;
  - any unit-test or acceptance-test rule-tag violation defined by the repository overlay (for example repository rulebook tags);
  - any GOAT audit finding of severity high or critical on a Core check (`[<CODE>-<SLUG>]`);
  - any blocking invariant defined by the repository-specific layers or rulebook.
- GOAT findings follow the GOAT severity and Core rules: medium, low and info GOAT findings, and findings on non-Core checks, are `Minor` and never block on their own.
- Only a fully clean report or a `Minor`-only report may yield `Ready to merge` or `Ready with minor follow-ups`.
