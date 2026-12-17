# Audit evidence contract

This file defines how GOAT-audit evidence is collected, recorded and trusted. The repository's audit pack layer appended below supplies the exact Tier 1/2/3 commands, file names, category eligibility, preflight probes and runtime URLs for this repository.

## 1. Run workspace

- The report lives at `docs/audits/GOAT-AUDIT-YYYY-MM-DD[-N].md`; the run workspace is `docs/audits/.work/<report-name>/` with `evidence/`, `categories/`, `verification/`, `issues/`, `advisories/`.
- Never overwrite an existing report or workspace: append `-2`, `-3`, … to the date suffix.
- Every evidence file is written under `evidence/` with a header recording the exact command (`$ <command>`), exit code and ISO timestamp. A small helper script may record the same header; never ad-hoc shell redirection of untrusted output.
- `evidence/INDEX.md` lists every evidence file with what it proves and which categories use it. Every claim cites `evidence/<file>` or a `file:line`.
- Snapshot repository metadata at preflight (`git rev-parse HEAD`, current branch, `git status --porcelain=v1`, tool versions, `gh auth status` and repository permission/admin status) and write it to `evidence/`.
- A failing or unavailable command is recorded once with its error; never retry it silently. Dependent checks become `⚠️ UNVERIFIED`.

## 2. Evidence tiers

The pack layer defines which commands belong to each tier and which categories need each tier. The tier model is fixed:

- **Tier 1 — always.** Baseline read-only evidence for every audit: dependency/outdated/license checks, configured rule-checker outputs, repository/platform metadata from read-only GitHub API calls, security-alert/draft-advisory/issue/label/run listings, and tool/repository snapshots.
- **Tier 2 — conditional build/test/artifact evidence.** Collected only when the audited categories include one that needs it (the pack layer maps categories to required Tier 2 commands). Examples: production build, built-output inventory, secret scan of built output, lint, typecheck, unit coverage, mutation testing, bundle-size checks. A partial audit whose categories need no build records `Tier 2 skipped (no selected category needs it)` in `evidence/INDEX.md`; dependent checks become `⚠️ UNVERIFIED` only when a required command failed.
- **Tier 3 — opt-in runtime probes.** Offered to the maintainer as a separate selection after scope, with an explicit warning when a prerequisite is unavailable. The pack layer lists the probes, URLs/pages, limits and cleanup rules. Probes are never run automatically and never assumed.
  - Preflight feasibility checks (for example Docker daemon reachability, required ports, whether existing artifacts exist) are recorded before asking; an unavailable probe is offered with its warning and fallback, not presented as runnable.
  - Probe cleanup must be guaranteed (for example stop a local server with a trap even on timeout), and a local probe must never stop or reconfigure a host service or data store.
  - Live probes stay minimal, sequential and respectful of host rate limits; each confirmed base URL is recorded in `evidence/`.
  - Skipped opt-in probes make dependent checks `⚠️ UNVERIFIED`, never FAIL and never PASS.

## 3. Safe command boundaries

- Run only read-only inspection commands and the evidence commands listed in the pack layer / profile scripts. Never run `--fix`, installs, dependency updates, `git add`/`commit`/`push`, history rewrites or GitHub mutations; every GitHub write goes through `git-operator` structured operations (`audit/triage.md`).
- **Sanitization boundary:** API responses that may contain secret literals or untrusted free text (for example secret-scanning alerts, security advisories, issues) must be requested with available redaction parameters and written through an explicit field allowlist; never persist raw secret fields, descriptions, bodies or comment fields in evidence files.
- Never read or print `.env` secrets; allowed example env files only as documented. Never include secrets, credentials, tokens or personal data in evidence files, reports or artifacts.
- Build and test commands produce expected generated artifacts (`dist/`, `.output/`, coverage output, tracked incremental test state). Keep them; never hand-edit, revert or delete them to hide a failure.
- Tracked incremental test state: if the repository tracks a file rewritten by a test command (for example mutation incremental state) and it already has uncommitted changes before the audit, do not overwrite it silently — skip the command, record the skip reason in `evidence/INDEX.md` and ask the maintainer to commit or stash it before re-running. The pack layer states any repository-specific rule.
- Shell/API probes must use safe flags only (for example read-only `curl` with bounded timeouts and output limited to headers/status), no mutations of remote systems.

## 4. Measured data and verification

- Numbers in the report (counts, percentages, sizes, durations) are produced by commands whose outputs are stored under `evidence/`; the command is cited. An uncomputed number is `⚠️ UNVERIFIED`, never a finding.
- Library-behavior claims are verified with `docs-fetcher` (one dispatch per library, parallel allowed) with the exact claims to confirm; the resulting URL is cited in the finding. A refuted claim moves to "Discarded false positives" with the docs URL. If the subagent is unavailable, use Context7 tools/`webfetch` directly and cite the URL.
- Record verification outcomes (`CONFIRMED`, `REFUTED`, `ADJUSTED`, `DECIDED`) in `verification/` documents and cite the verifier batch in each finding.
- Measured-data entries in the report reference their evidence file and exact command; unavailable or skipped tiers are stated explicitly, never presented as measured.
- The pack layer appended below owns the exact evidence profile for this repository: Tier 1/2/3 command lists, file names, category eligibility maps, preflight probes, runtime probes/URLs and any repository-specific incremental-state handling.
