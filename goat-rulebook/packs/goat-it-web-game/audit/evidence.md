## Preflight and run setup (goat-it-web-game)

- Verify authentication and admin right: `gh auth status`; `gh api repos/antoinezanardi/goat-it-web-game --jq .permissions.admin`. If not admin, 🔒 findings can only be skipped or decided; report the limitation.
- Snapshot the repository: `git rev-parse HEAD`, `git branch --show-current`, `git status --porcelain=v1` → `evidence/git-state.txt`; `node --version`, `pnpm --version`, `gh --version` → `evidence/tool-versions.txt`. A missing tool is recorded once with its error and every dependent check becomes `⚠️ UNVERIFIED` with that reason.
- Choose the report name `GOAT-AUDIT-YYYY-MM-DD` (local date); if it exists append `-2`, `-3`, … — never overwrite. Create `docs/audits/.work/<report-name>/` with `evidence/`, `categories/`, `verification/`, `issues/`, `advisories/`.
- Load the previous audit report (latest existing `docs/audits/GOAT-AUDIT-*.md`, Appendix B findings index) for the delta section; the first run states "First GOAT audit".
- Build `decisions.md` in the run directory from the documented decisions listed in the pack `audit/index.md` and from the `## GOAT audit decisions` entries of every mapped decision doc with doc path and line.
- Scope selection: use the bundles declared in this repository's pack manifest (docs and agents `DOCS`, `AGENT`; security and platform `SEC`, `SUP`, `CICD`, `PLAT`, `OPS`, `REL`; product experience `LOGIC`, `PERF`, `A11Y`, `I18N`, `SEO`, `PWA`; engineering quality `UX`, `ARCH`, `STACK`, `CODE`, `TEST`, `PRIV`) plus the full 20-category option unless arguments name categories; write the selection to `evidence/scope.md`. Never preselect a full run.
- Before offering Tier 3, record feasibility in `evidence/tier3-preflight.txt`: `docker info` (daemon reachable), whether `.output/` exists, and whether the pinned Lighthouse runner is available (`pnpm --version` plus a reachable Chrome/Chromium). An unavailable prerequisite is offered with its warning, never presented as runnable. Never stop or reconfigure host services.

## Tier 1 evidence commands (goat-it-web-game)

All outputs are written under `evidence/` with the command header, exit code and ISO timestamp, and indexed in `evidence/INDEX.md`. Tier 1 serves every category.

- `pnpm audit --json` → `evidence/pnpm-audit.json`; `pnpm audit --prod --json` → `evidence/pnpm-audit-prod.json`
- `pnpm outdated --format json` → `evidence/pnpm-outdated.json`
- `pnpm licenses list --json` → `evidence/pnpm-licenses.json`
- `pnpm dedupe --check` → `evidence/pnpm-dedupe-check.txt`
- `pnpm ls --depth 0 --json` → `evidence/pnpm-ls.json`
- `pnpm run lint:oxlint:check-rules` → `evidence/oxlint-rules.txt` (`package.json:64`)
- `gh api repos/antoinezanardi/goat-it-web-game` → `evidence/gh-repo.json`; `…/rulesets` → `evidence/gh-rulesets.json`
- `…/branches/main/protection` → `evidence/gh-protection-main.json`; `…/branches/develop/protection` → `evidence/gh-protection-develop.json` (a 404 is recorded, not retried)
- `…/private-vulnerability-reporting` → `evidence/gh-pvr.json`; `…/actions/permissions` → `evidence/gh-actions-permissions.json`; `…/actions/permissions/workflow` → `evidence/gh-actions-workflow-permissions.json`; `…/environments` → `evidence/gh-environments.json`
- Deployment environment branch policies: `gh api "repos/antoinezanardi/goat-it-web-game/environments/Docker%20Image%20Production/deployment-branch-policies"` → `evidence/gh-environment-branch-policies-production.json`; `gh api "repos/antoinezanardi/goat-it-web-game/environments/Docker%20Image%20Staging/deployment-branch-policies"` → `evidence/gh-environment-branch-policies-staging.json`. `protection_rules` and `deployment_branch_policy` are read from `evidence/gh-environments.json`, and branch/tag name patterns come from the `deployment-branch-policies` files; a 404 on that endpoint means `custom_branch_policies` is false and `deployment_branch_policy` in `evidence/gh-environments.json` distinguishes protected-branches-only from unrestricted. `can_admins_bypass` is read from `evidence/gh-environments.json`, with manual fallback to the "Allow administrators to bypass configured protection rules" UI setting if the field is absent
- Alerts and advisories with redaction and a `jq` field allowlist (same shape as the shared sanitization rule): `dependabot/alerts?state=open&per_page=100` → `evidence/gh-dependabot-alerts.json`; `code-scanning/alerts?state=open&per_page=100` → `evidence/gh-code-scanning-alerts.json`; `secret-scanning/alerts?state=open&hide_secret=true&per_page=100` → `evidence/gh-secret-scanning-alerts.json` with the `jq` allowlist `number`, `state`, `secret_type`, `created_at`, `resolution`, `push_protection_bypassed`, `push_protection_bypassed_at` (never the secret value); `security-advisories?state=draft&per_page=100` → `evidence/gh-draft-advisories.json`
- Repository security settings: the `security_and_analysis` object of `evidence/gh-repo.json` covers secret scanning and push protection; the Scorecard result is read from the published Scorecard workflow output or code-scanning alerts into `evidence/scorecard.json` (otherwise `manual`).
- `find content app/i18n/locales -type f | sort` → `evidence/content-locales.txt` (locale and content inventory); read-only `grep`/`jq` over the locale files serve the I18N command checks.
- `gh label list --json name --limit 200` → `evidence/gh-labels.json` (names only)
- `gh issue list --state open --limit 300 --json number,state,labels,url` → `evidence/gh-open-issues.json` (no titles or bodies persisted)
- `gh run list --limit 30 --json name,conclusion,headBranch,event,createdAt` → `evidence/gh-runs.json`

Read-only GitHub API inspection is evidence collection only; all GitHub writes go through `git-operator` operations (`audit/triage.md`).

## Tier 2 evidence commands (goat-it-web-game)

Collect Tier 2 only when the selected categories include SEC, SUP, PLAT, OPS, PERF, PWA, SEO, I18N, CODE, STACK or TEST (other categories use Tier 1 and static reads, plus Tier 3 where their checks are `runtime`; DOCS adds its opt-in maintainer-authorized fresh-clone procedure without triggering Tier 2). A partial run needing no build records `Tier 2 skipped (no selected category needs it)` in `evidence/INDEX.md`.

- `pnpm run build` (`package.json:46`) → `evidence/build.txt`; then `find .output -type f | sort` and `du -ab .output/public | sort -n` → `evidence/output-inventory.txt` (read the built `sw.js`, web manifest, `robots.txt` and `sitemap.xml` in place; SUP artifact checks derive from the package inventory under `.output/server/node_modules` listed in `output-inventory.txt`; I18N-BUILT-MESSAGES-HASHED is read from the built output)
- `pnpm run check:bundle-size` (`package.json:51`) → `evidence/bundle-size.json`
- `pnpm run check:secrets-in-built-output` (`package.json:50`) → `evidence/secrets-scan.txt`
- `pnpm run lint` (`package.json:55`) → `evidence/lint.txt`
- `pnpm run typecheck` (`package.json:54`) → `evidence/typecheck.txt`
- `pnpm run test:unit:cov` (`package.json:69`) → `evidence/unit-coverage.txt` (the I18N command checks derive from the unit i18n specs it runs)

Opt-in standalone tools (not project scripts; the maintainer authorizes each and pins its version at authorization time, recorded in `evidence/INDEX.md`; an unavailable tool makes dependent checks `⚠️ UNVERIFIED`):

- `pnpm dlx knip` → `evidence/knip.txt` for the dead-code, unused-dependency and unused-export checks.
- A secret scanner over the full git history (for example gitleaks) with redacted output and match counts only → `evidence/history-secrets.txt` for SUP-FULL-HISTORY-SECRET-SCAN; never persist a matched value.
- Workflow linters (`actionlint`, `zizmor`) over `.github/workflows` and `.github/actions` → `evidence/workflow-lint.txt` for the CICD lint and audit checks.
- Mutation testing on the documented critical modules, only when a mutation script exists and the maintainer authorizes it; the shared tracked-state rule applies to rewritten state.
- Sonar public read-only endpoints for the project key in `sonar-project.properties` (`api/measures/component?component=<key>&metricKeys=duplicated_lines_density,cognitive_complexity`, `api/qualitygates/project_status?projectKey=<key>`) → `evidence/sonar.json`, covering the duplication and complexity gate checks and the CICD Sonar checks; an unauthenticated refusal makes them `manual`.
- DOCS link probe for DOCS-BADGES-AND-LINKS-LIVE: HEAD requests on at most 100 distinct URLs taken from README, `docs/` and `.github/` Markdown, one request per second, `--max-time 10`, `--max-redirs 3` → `evidence/doc-links.txt`.
- Maintainer-authorized DOCS fresh-clone verification: clone the repository into a disposable directory outside the repository (for example under the approved temporary directory), follow only `README.md` commands (`pnpm install --frozen-lockfile`, start the Dockerized API sandbox, run the development server), probe the served URL, record commands/results in `evidence/docs-fresh-clone.txt`, then remove the disposable clone; never run inside the audited repository, never read `.env*` beyond allowed examples, and never reuse a developer sandbox.

No mutation-testing script exists in this repository, and no tracked incremental test state is defined; the shared tracked-state rule still applies to any tracked file a command rewrites.

## Tier 3 evidence probes (goat-it-web-game)

Tier 3 runs only when opted in by the maintainer (acceptance suite, local runtime, live GETs, none); skipped probes make dependent checks `⚠️ UNVERIFIED`, never FAIL and never PASS.

- **Acceptance suite:** requires the Docker API sandbox (`pnpm run docker:api-sandbox:start`, `package.json:79`; stop with `pnpm run docker:api-sandbox:stop`, `package.json:80`, only when the audit started it, even if the run failed). Then `pnpm run test:acceptance` (`package.json:74`, builds first) → `evidence/acceptance.txt`. Docker unavailable → `⚠️` for dependent checks. Browser prerequisites (`pnpm run test:acceptance:prepare`, `package.json:72`) are an install and need explicit maintainer authorization.
- **Local runtime:** build with `pnpm run test:acceptance:build` (`package.json:73`), start the built test server exactly as `tests/acceptance/features/support/hooks.ts` does (same command, env file and port; read the file, never print env contents), wait for `/healthz` with a bounded retry loop (for example 30 attempts, 1 second apart; timeout = unavailable evidence). Probe with `curl -sS --connect-timeout 3 --max-time 10 -D - -o /dev/null` on `/`, `/game`, `/rules`, `/offline`, `/api/goat-it-api/question-themes`, `/healthz`, `/readyz`, `/this-page-does-not-exist` and one hashed `/_nuxt/` asset → `evidence/local-headers.txt`. Also request `/` twice (nonce freshness) and save the bodies of `/`, `/game` and `/rules` with `--max-filesize` for checks that need rendered HTML.
- **Lighthouse:** `pnpm dlx lighthouse@13.6.0 <url> --output=json --output-path=<run>/evidence/lighthouse/<page>-<device>-<n>.json --quiet --chrome-flags="--headless"` (add `--preset=desktop` for desktop) on `/`, `/game`, `/rules`, mobile and desktop, 3 runs each, median reported → `evidence/lighthouse-summary.md`. Sequential, no parallel runs; no load testing.
- **Container image (opt-in, needs `docker info`):** build with `pnpm run docker:build` (`package.json:76`; per-platform scripts at `package.json:77-78`, booted with `--platform`); the image is `goat-it-web-game`, port 3002, `HEALTHCHECK` on `/healthz`. Run with `--env-file envs/.env.example` only (never other env files); if the placeholder values fail boot validation the maintainer supplies sandbox values, otherwise dependent checks are `⚠️ UNVERIFIED`. Probes: cold boot (poll `/healthz`, 30 attempts, 1 s apart, record elapsed time → PLAT-COLD-BOOT-TIME-MEASURED); invalid config (empty one variable from `.env.example`, expect a non-zero exit within the documented window → PLAT-INVALID-CONFIG-FAILS-FAST-BOOT); termination drain (a slow request, then stopping the container, then reading its exit code); read-only soak (`--read-only --tmpfs /tmp`, one request per 10 s for the documented soak, grep logs for `EROFS`); readiness under upstream outage (start an isolated audit-owned API sandbox, stop it with `pnpm run docker:api-sandbox:stop` and poll `/readyz` for the documented TTL → PLAT-READINESS-REFLECTS-OUTAGE-TTL; never stop a pre-existing developer sandbox, and when no audit-owned sandbox exists record `PLAT-READINESS-REFLECTS-OUTAGE-TTL` unavailable); `docker history --no-trunc` scanned with match counts only and a `find` for secret-like files through `docker run --entrypoint sh` printing paths only.
- **Image scanners (opt-in standalone CLIs):** `trivy image --severity HIGH,CRITICAL --format json` (base-image end-of-life warning; Node major support compared manually) and `hadolint --failure-threshold warning --format json Dockerfile`.
- **Registry probes (opt-in, image and tag confirmed with the maintainer):** `docker buildx imagetools inspect` (multi-arch manifest; SBOM through `--format '{{ json .SBOM }}'`) and `gh attestation verify oci://<image>@<digest> --owner antoinezanardi` for the provenance and SBOM checks.
- **Browser behaviour:** `runtime` checks about browser behaviour (A11Y, UX, I18N, PWA, LOGIC, REL, SEC, PRIV, ARCH-REGISTRATIONS-SURVIVE-MOVES and the PERF interaction checks) are collected by the acceptance suite when a scenario covers them, otherwise by a recorded manual browser run (a DevTools Performance recording with 4× CPU throttling for PERF-NO-LONG-TASKS-INTERACTIONS and PERF-INTERACTION-LATENCY-200MS); they are never silently `⚠️ UNVERIFIED`.
- **Field data:** PERF-FIELD-VITALS-P75 and PERF-TTFB-BUDGET-P75 read the field values for the confirmed live URL from a public field-data report or the maintainer's RUM export, mobile and desktop separately, with `curl --connect-timeout 3 --max-time 10 -w '%{time_starttransfer}'` samples as a cross-check; without field data they are `⚠️ UNVERIFIED`.
- **Server cleanup:** stop the local server with a trap even when a probe or Lighthouse run fails; never stop or reconfigure other host processes.
- **Live probes:** after confirming base URLs with the maintainer (production and staging, prefilled from `docs/operations.md`; custom answer allowed), run `curl -sS --connect-timeout 3 --max-time 10 -D - -o /dev/null -H "Accept-Encoding: br, gzip"` on `/`, `/game`, `/rules`, `/robots.txt`, `/sitemap.xml`, `/manifest.webmanifest`, `/.well-known/security.txt`, `/healthz`, `/readyz`, `/api/goat-it-api/question-themes` and `/this-page-does-not-exist`; `curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w "%{http_version} %{ssl_verify_result} %{remote_ip}\n"` on `/`; `curl -sS --connect-timeout 3 --max-time 10 -D - -o /dev/null http://<host>/` → `evidence/live-<env>.txt`. SEO and i18n variants: foreign `Accept-Language`, a Googlebot user-agent string, mobile and desktop user agents, `?utm_source`, trailing-slash and uppercase path variants, and a locale cookie per supported locale (cookie name read from the shared cookie enum); each sitemap `<loc>`, the favicon href (dimensions via `file`), the `og:image` with HEAD, and page bodies for title, canonical, Open Graph and JSON-LD. HSTS preload status is read manually on the public preload-list site. Requests are sequential, GET/HEAD-style only, well under 60 requests per minute per host; record each confirmed base URL.

## Category eligibility and evidence types (goat-it-web-game)

| Evidence type | Collected by |
| --- | --- |
| `static` | Tier 1 snapshots plus direct file reads (`Look` globs) |
| `artifact` | Tier 2 `.output/` inventory, built `sw.js`/manifest/`robots.txt`/`sitemap.xml`, bundle-size and secrets scan |
| `command` | Tier 1 `pnpm`/`gh` outputs, Tier 2 lint, typecheck, unit coverage and the opt-in standalone tools (knip, history scanner, workflow linters, Sonar, link probe, DOCS fresh-clone verification) |
| `runtime` | Tier 3 acceptance, local headers, Lighthouse, live probes |
| `manual` | Human verification recorded in the run with its procedure (below), else `⚠️ UNVERIFIED` with the reason |

| Tier | Categories |
| --- | --- |
| Tier 1 | all 20: SEC SUP CICD PLAT OPS REL LOGIC PERF A11Y I18N SEO PWA UX ARCH STACK CODE TEST PRIV DOCS AGENT |
| Tier 2 | SEC SUP PLAT OPS PERF PWA SEO I18N CODE STACK TEST |
| Tier 3 acceptance | LOGIC REL A11Y I18N UX TEST SEC ARCH |
| Tier 3 local runtime and Lighthouse | SEC PLAT OPS REL PERF A11Y I18N SEO PWA UX |
| Tier 3 container image and registry (opt-in) | PLAT SUP |
| Tier 3 live | SEC PLAT OPS REL PERF I18N SEO PWA PRIV |

Categories without an eligible tier selected (for example CICD, AGENT) rely on Tier 1, the opt-in standalone tools and static reads only; DOCS relies on Tier 1, its opt-in maintainer-authorized fresh-clone procedure and static reads, without triggering the Tier 2 build gate.

## Manual verification procedures (goat-it-web-game)

A `manual` check is verified by a human with the procedure below; the result, date and operator are recorded in the run, otherwise the check is `⚠️ UNVERIFIED` with the reason. Every auditor-performed procedure is read-only; where a procedure requires a maintainer-side action (such as triggering a controlled staging error or providing an authorized load/soak run), the auditor only inspects the resulting evidence.

- SUP-CUSTOM-PUSH-PROTECTION-PATTERNS: read the repository and organization secret-scanning settings and compare the custom patterns with the documented list; record names only.
- SUP-SCORECARD-SCORE-AT-TARGET: read the latest published Scorecard result (workflow output, code-scanning results or the public Scorecard viewer) and compare the aggregate score and each below-maximum check with the recorded reasons.
- SEC-AIM-HEADERS-OBSERVATORY-TOP-GRADE: scan the confirmed live host with the public HTTP Observatory viewer and record the grade and failed tests.
- PRIV-CAPTURED-EVENTS-NO-PERSONAL-DATA: the maintainer triggers a controlled test error on staging through the documented safe procedure and inspects the resulting Sentry event in the authorized Sentry project UI or API; record only pass/fail for IP, cookies, headers, query string, request body and stack-frame variables, never the event payload or personal data; without authorized access record `⚠️ UNVERIFIED`.
- REL-OVERLOAD-SHEDS-LOAD: review the dated authorized load-test record produced outside the audit at the documented overload factor over expected peak traffic; confirm 429/503 answers and recovery when load drops with no crash or restart loop; record the evidence path and result; never run load tests from the audit.
- REL-SOAK-STABILITY: review the dated authorized soak record of at least the documented duration at steady load; confirm flat latency and error rate with no unbounded prefetch-buffer or history growth; record the evidence path and result; never run the soak from the audit.
- Every other `manual` check: follow its criterion with the evidence named in its `Src`, record the observed result and where the artifact is stored.

The PERF, PLAT and ARCH checks collected by recorded browser runs, outage probes or field-data reports keep their `runtime` or `command` Evidence; their procedures are in the Tier 3 sections above.

## Safe command boundaries (goat-it-web-game)

- Run only read-only inspection, the evidence commands above and profile scripts explicitly authorized for evidence; never run `--fix` scripts, installs, dependency updates, git mutations or GitHub mutations, with the single exception of the maintainer-authorized DOCS fresh-clone procedure run in a disposable directory outside the repository and removed afterwards; every other install stays forbidden.
- Expected tool side effects are kept: `.output/`, `.nuxt/`, coverage output and Lighthouse JSON; never edit source or hand-edit generated artifacts.
- Never read or print `.env` secrets; only `.env.example` files as documented, and never production, preproduction or backup env files. Never include secrets, tokens or personal data in evidence, reports or artifacts.
- Raw GitHub issue bodies and titles, advisory descriptions, label descriptions and raw API free text are summarized, never copied; collect with redaction parameters (`hide_secret=true`) and explicit `jq` allowlists.
- Probes are read-only requests with bounded timeouts and output limited to headers or status; no destructive calls and no load testing.
- The pack `audit/index.md` decision-doc mapping, category bundles and design triggers are the repository-specific profile for this evidence collection.
