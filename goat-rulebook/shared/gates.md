# Quality gates

Profile `scripts` and `qualityGate` define the exact commands and order for this repository. The family layer and consumer-overlay layers appended below define repository-specific gate semantics, relevance rules, auto-fix constraints and prohibitions; audit packs never contribute to this file.

## 1. Execution contract

1. **Determine scope read-only.** Inspect changed paths with `git status --short --untracked-files=all`, `git diff HEAD --name-only`, plus `git diff BASE_SHA..HEAD --name-only` when a base commit is supplied. Read this file before running any gate.
2. **Relevance check.** For each `qualityGate` step, apply the family and consumer-overlay relevance rules:
   - explicitly not relevant to the changed paths/scopes → mark `⏭️ skipped (not relevant: <rule + changed paths>)` and do not run it;
   - conservative default: if scope is uncertain, a rule is ambiguous, or any changed path could affect the step → **run it**. Skipping requires an explicit rule match with evidence.
3. **Run relevant steps strictly in `qualityGate` order, sequential (no parallelism)**, using the command from profile `scripts[step]` (never invent or hardcode an alternative command). Record each passing step in the running log/todo.
4. **Re-runs:** after each auto-fix, recompute the changed scope and the relevance of **every** `qualityGate` step — including steps skipped earlier — and run each newly relevant step in `qualityGate` order; also re-run from the failing step through the remaining relevant steps so downstream gates re-validate the fixed tree. Report `PASS` only when every relevant step passed in order after the last relevant fix.
5. **No gate applicable:** if every `qualityGate` step is irrelevant to the changed paths (for example a docs-only change matching the family/consumer-overlay rules), report `PASS — no gate applicable` with the skipped steps and changed-path evidence.
6. **Not-run failures:** a gate that cannot run (an unavailable prerequisite service or tool, environment failure, or a fix needing the user) is `⏭️ not run (reason)` — never a pass. Overall status is `FAIL` unless the user explicitly waives that gate. CI-only gates are reported as "not run locally — CI only (not guessed)".
7. **If out of steps:** stop and report `FAIL` with the gates completed so far and the next step.

## 2. Auto-fix discipline

- **Read before writing:** before any auto-fix that creates, edits, moves or deletes a file, read `docs/architecture.md`, `AGENTS.md`, `review.md` and `gates.md`. Keep the change inside placement, naming, companion, dependency and invariant rules. Report any mismatch you cannot safely resolve within the failing gate instead of forcing the fix.
- **Root causes only:** never weaken a guard, check, threshold, test or assertion; never add secret-scan allow-lists or lint disables without the repository's allowed justified pattern; never make fixtures look like real secrets (`CHANGE_ME`, `*.invalid`, runtime-generated values).
- **Consistency drift:** fix guard/consistency failures by updating every affected file together (shared configuration/constants, generated lists, docs thresholds), never by editing the guard to accept drift.
- **Behavior changes:** when a fix changes behavior, configuration, thresholds, scripts, routes or environment variables, update every maintained guide and companion file documented by `review.md` in the same fix.
- **No hidden failures:** all edits stay in the working tree. Never run git mutations (`add`, `commit`, `push`, `stash`, `reset`, `restore`, `checkout`), never restore/delete files or generated state to hide a failure, and report the resulting diff with `git diff --stat`.
- **Tool behavior is verified:** never infer a CLI flag, directive, workflow expression, error meaning or tool behavior from training data. Dispatch `docs-fetcher` for the one tool concerned and cite its summary; if docs were not fetched, report the point as `⚠️ UNVERIFIED`.
- **Safe inspection only:** run only profile gate commands, their documented scoped/fix variants and the read-only inspection commands allowed by the agent. Never run deploy, backup, restore, server reload, health-check, environment-sync, remote/SSH or destructive container/service operations; family and consumer-overlay layers add repository-specific prohibitions.

## 3. Universal step semantics

- **Step keys:** each `qualityGate` step is a profile script key; the family layer and consumer overlay define what that step checks, its documented scoped/fix variants, thresholds and safe limits. Apply only semantics defined for this repository; never assume a step type or tool.
- **Scoped vs full:** during fix loops use only documented scoped/fix variants; the full configured step validates before PASS.
- **Root causes:** fix at root cause; never weaken guards, checks, thresholds, tests or assertions; never bypass a check.
- **Generated/tracked state:** preserve expected generated or tracked incremental state; never revert/delete to hide a failure; report it with `git diff --stat`.
- **CI-only/unavailable:** report CI-only gates as "not run locally — CI only (not guessed)"; unavailable gates as `⏭️ not run (reason)`, never as pass.
- **Step-type specifics:** formatting/lint, static/type checks, unit/contract/acceptance tests, mutation, validation, build and security scans follow the profile, family layer and consumer overlay (documented variants, thresholds and limits); never assume a tool or step type not defined there.
- **Gate log and report:** record every gate status (`✅`, `❌`, `⏭️ skipped (rule + paths)`, `⏭️ not run (reason)`), commands run, changes made with files, CI-only/unverified items and `git diff --stat`.

## 4. Evidence and safety baseline

- Never read or print `.env`/`.env.*` secrets; only `.env.example` may be read where allowed, and never production/preproduction/backup env files.
- Never exfiltrate repository data or push anything; no network mutations.
- Never bypass a permission denial — surface it in the report.
- A step marked `⏭️ skipped` or `⏭️ not run` is never counted as a pass for another step or for the overall gate.
