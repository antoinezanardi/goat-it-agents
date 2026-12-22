## Preflight and run setup (goat-it-api)

- Verify authentication and admin right: `gh auth status`; `gh api repos/antoinezanardi/goat-it-api --jq .permissions.admin`. If not admin, 🔒 findings can only be skipped or decided; report the limitation.
- Snapshot the repository: `git rev-parse HEAD`, `git branch --show-current`, `git status --porcelain=v1` and tool versions (`node --version`, `pnpm --version`, `gh --version`) into `evidence/` files.
- Choose the report name `GOAT-AUDIT-YYYY-MM-DD` (local date); if it exists append `-2`, `-3`, … — never overwrite. Create `docs/audits/.work/<report-name>/` with `evidence/`, `categories/`, `verification/`, `issues/`, `advisories/`.
- Load the previous audit report (latest existing `docs/audits/GOAT-AUDIT-*.md`, Appendix B findings index) for the delta section.
- Build `decisions.md` in the run directory from the documented decisions listed in the pack `audit/index.md` and from the `## GOAT audit decisions` entries of every mapped decision doc with doc path and line.
- Scope selection: use the bundles declared in this repository's pack manifest (`docs-agents`, `security-supply-chain`, `platform-operations`, `product-contract-data`, `engineering-quality`) plus the full 18-category option unless arguments name categories; write the selection to `evidence/scope.md`.
- Before offering Tier 3 probes, record feasibility in `evidence/tier3-preflight.txt`: `docker info` (daemon reachable), `lsof -nP -iTCP:27019 -sTCP:LISTEN` (acceptance compose publishes 27019) and whether `dist/` exists. If port 27019 is held by a non-project process, offer the acceptance suite with the warning "blocked by a local mongod on 27019" and recommend the local built-server header pass as fallback. Never stop or reconfigure the host's database.

## Tier 1 evidence commands (goat-it-api)

All outputs are written under `evidence/` with the command header, exit code and ISO timestamp, and indexed in `evidence/INDEX.md`.

- `pnpm audit --json` → `evidence/pnpm-audit.json`
- `pnpm audit --prod --json` → `evidence/pnpm-audit-prod.json`
- `pnpm outdated --format json` → `evidence/pnpm-outdated.json`
- `pnpm licenses list --json` → `evidence/pnpm-licenses.json`
- `pnpm dedupe --check` → `evidence/pnpm-dedupe-check.txt`
- `pnpm ls --depth 0 --json` → `evidence/pnpm-ls.json`
- `pnpm run lint:oxlint:check-rules` → `evidence/oxlint-rules.txt`
- `pnpm run lint:eslint:check-rules` → `evidence/eslint-rules.txt`
- `gh api repos/antoinezanardi/goat-it-api` → `evidence/gh-repo.json`
- `gh api repos/antoinezanardi/goat-it-api/rulesets` → `evidence/gh-rulesets.json`
- `gh api repos/antoinezanardi/goat-it-api/branches/main/protection` → `evidence/gh-protection-main.json`
- `gh api repos/antoinezanardi/goat-it-api/branches/develop/protection` → `evidence/gh-protection-develop.json` (a 404 on develop is recorded, not retried)
- `gh api repos/antoinezanardi/goat-it-api/private-vulnerability-reporting` → `evidence/gh-pvr.json`
- `gh api repos/antoinezanardi/goat-it-api/actions/permissions` → `evidence/gh-actions-permissions.json`
- `gh api repos/antoinezanardi/goat-it-api/actions/permissions/workflow` → `evidence/gh-actions-workflow-permissions.json`
- `gh api repos/antoinezanardi/goat-it-api/environments` → `evidence/gh-environments.json`
- Deployment environment branch policies: `gh api "repos/antoinezanardi/goat-it-api/environments/Docker%20Image%20Production/deployment-branch-policies"` → `evidence/gh-environment-branch-policies-production.json`; `gh api "repos/antoinezanardi/goat-it-api/environments/Docker%20Image%20Staging/deployment-branch-policies"` → `evidence/gh-environment-branch-policies-staging.json`. `protection_rules` and `deployment_branch_policy` are read from `evidence/gh-environments.json`, and branch/tag name patterns come from the `deployment-branch-policies` files; a 404 on that endpoint means `custom_branch_policies` is false and `deployment_branch_policy` in `evidence/gh-environments.json` distinguishes protected-branches-only from unrestricted. `can_admins_bypass` is read from `evidence/gh-environments.json`, with manual fallback to the "Allow administrators to bypass configured protection rules" UI setting if the field is absent
- `gh api "repos/antoinezanardi/goat-it-api/dependabot/alerts?state=open&per_page=100" --paginate --slurp --jq 'add // [] | map({number, state, dependency: {package: {ecosystem: .dependency.package.ecosystem, name: .dependency.package.name}, manifest_path: .dependency.manifest_path}, security_advisory: {ghsa_id: .security_advisory.ghsa_id, severity: .security_advisory.severity, cve_id: .security_advisory.cve_id, published_at: .security_advisory.published_at, updated_at: .security_advisory.updated_at}, html_url, created_at, updated_at, dismissed_at, fixed_at})'` → `evidence/gh-dependabot-alerts.json`
- `gh api "repos/antoinezanardi/goat-it-api/code-scanning/alerts?state=open&per_page=100" --paginate --slurp --jq 'add // [] | map({number, state, rule: {id: .rule.id, name: .rule.name, severity: .rule.severity, security_severity_level: .rule.security_severity_level}, tool: {name: .tool.name, version: .tool.version}, most_recent_instance: {ref: .most_recent_instance.ref, category: .most_recent_instance.category, analysis_key: .most_recent_instance.analysis_key, state: .most_recent_instance.state}, html_url, created_at, updated_at, dismissed_at, fixed_at})'` → `evidence/gh-code-scanning-alerts.json`
- `gh api "repos/antoinezanardi/goat-it-api/secret-scanning/alerts?state=open&hide_secret=true&per_page=100" --paginate --slurp --jq 'add // [] | map({number, state, secret_type, secret_type_display_name, provider, validity, publicly_leaked, multi_repo, created_at, updated_at, html_url, has_more_locations})'` → `evidence/gh-secret-scanning-alerts.json`
- `gh api "repos/antoinezanardi/goat-it-api/security-advisories?state=draft&per_page=100" --paginate --slurp --jq 'add // [] | map({ghsa_id, state, severity, cve_id, created_at, updated_at, html_url})'` → `evidence/gh-draft-advisories.json`
- `gh label list --json name --limit 200 --jq '[.[] | {name}]'` → `evidence/gh-labels.json`
- `gh issue list --state open --limit 300 --json number,state,labels,url --jq '[.[] | {number, state, url, labels: [.labels[].name]}]'` → `evidence/gh-open-issues.json`
- `gh run list --limit 30 --json name,conclusion,headBranch,event,createdAt` → `evidence/gh-runs.json`
- `gh release list --limit 30 --json tagName,isDraft,isPrerelease,publishedAt` and `git tag --list` → `evidence/releases.txt`
- `gh api "repos/antoinezanardi/goat-it-api/secret-scanning/alerts?hide_secret=true&per_page=100" --paginate --slurp --jq 'add // [] | map(select(.push_protection_bypassed)) | map({number, state, resolution, push_protection_bypassed_at})'` → `evidence/gh-push-protection-bypasses.json`
- For every action not owned by GitHub: `gh api repos/<owner>/<repo> --jq '{full_name, archived, pushed_at}'` → `evidence/gh-third-party-actions.json`

Read-only GitHub API inspection is evidence collection only; all GitHub writes go through `git-operator` operations (`audit/triage.md`).

## Tier 2 evidence commands (goat-it-api)

Collect Tier 2 only when the selected categories include SEC, SUP, PLAT, OPS, PERF, CODE, STACK or TEST. A partial run whose categories need no build records `Tier 2 skipped (no selected category needs it)` in `evidence/INDEX.md`.

- `pnpm run build` → `evidence/build.txt`; then `find dist -type f | sort` and `du -ab dist | sort -n` → `evidence/dist-inventory.txt` (read built `dist/main.js` and generated files in place).
- `pnpm run check:secrets-in-built-output` → `evidence/secrets-scan.txt`
- `pnpm run lint` → `evidence/lint.txt`
- `pnpm run typecheck` → `evidence/typecheck.txt`
- `pnpm run test:unit:cov` → `evidence/unit-coverage.txt`
- `pnpm run test:mutation` → `evidence/mutation.txt`

**Mutation incremental state rule (goat-it-api):** `tests/mutation/incremental/incremental.json` is tracked and rewritten by the mutation run. Keep the produced state and never revert it (`AGENTS.md`). Before running mutation, check `git status --porcelain -- tests/mutation/incremental/incremental.json`: if the tracked file already has uncommitted changes, do not overwrite them — skip the mutation run, record `mutation skipped (uncommitted incremental state)` in `evidence/INDEX.md`, and ask the maintainer to commit or stash it before re-running.

Opt-in standalone commands (not project scripts; the maintainer authorizes each and pins its version, recorded in `evidence/INDEX.md`; an unavailable tool makes dependent checks `⚠️ UNVERIFIED`):

- A secret scanner over the full git history (for example gitleaks) with redacted output and match counts only → `evidence/history-secrets.txt`.
- `pnpm dlx knip` → `evidence/knip.txt` for the unused and undeclared dependency checks.
- `pnpm exec vitest run --sequence.shuffle` → `evidence/unit-shuffle.txt` for the order-independence check.
- Package executor invocations quoted in the maintained documents, run with `--help` or a dry run → `evidence/doc-invocations.txt`.
- A link probe (HEAD requests on at most 100 distinct documentation URLs, one per second, `--max-time 10`) → `evidence/doc-links.txt`.
- Container image (needs `docker info`; build the production image with the repository Dockerfile): boot on each published platform, measure cold boot, run read-only with a tmpfs temporary directory for the documented soak, and scan `docker history --no-trunc` with match counts only → `evidence/image-probes.txt`.
- Registry probes on the image and tag confirmed with the maintainer: `gh attestation verify oci://<image>@<digest> --owner antoinezanardi` and `docker buildx imagetools inspect` (manifest and SBOM) → `evidence/registry-probes.txt`.

## Tier 3 evidence probes (goat-it-api)

Tier 3 runs only when opted in by the maintainer; skipped probes make dependent checks `⚠️ UNVERIFIED`, never FAIL and never PASS.

- **Acceptance suite:** probe Docker and port 27019 first. Run `pnpm run docker:acceptance-tests:start`, then `pnpm run test:acceptance` → `evidence/acceptance.txt`, then `pnpm run docker:acceptance-tests:stop` even when the run failed. If compose start fails twice with a port conflict, stop, record both attempts and use the local built-server header pass fallback when accepted. Docker unavailable → `⚠️` for dependent checks.
- **Local runtime header pass:** ensure the build is current (Tier 2 build or rebuild if `dist/main.js` is missing, because typecheck/unit coverage can clean it). Start the built test server with `pnpm run start:prod:test` (`NODE_ENV=test` loads `env/.env.test`; `SERVER_PORT=4242`), wait for `http://localhost:4242/health` with a bounded retry loop (for example 30 attempts, 1 second apart); a timeout is recorded as unavailable evidence. Probe with `curl -sS --connect-timeout 3 --max-time 10 -D - -o /dev/null` on `/health`, `/`, `/docs`, `/questions`, `/question-themes` and `/this-page-does-not-exist` → `evidence/local-headers.txt`. Stop the server with a trap even when a probe times out.
- **Localized parsing probe:** while the local built test server runs (same `pnpm run start:prod:test` start/wait/trap flow as the header pass), send a small sequential set of read-only `curl` GET requests with bounded timeouts (`--connect-timeout 3 --max-time 10`) to the documented localized public list endpoint (for example `/questions`) with a small set of documented `Accept-Language` header variants (absent header, wildcard, invalid locale, fallback locale, another supported locale with region/quality values), recording HTTP status and a minimal bounded excerpt of the resolved localized field (public content only) into `evidence/local-i18n-probe.txt`. Reference the documented locales and parsing policy in `docs/i18n.md` and the localization configuration instead of hardcoding a full locale list or expected mapping. Keep output bounded, requests sequential and few, record no secrets or credentials, and record the probe as unavailable when the server or endpoint is unavailable (dependent check becomes `⚠️ UNVERIFIED`).
- **Live probes:** after confirming base URLs with the maintainer (production `https://api.goat-it.fr`; staging prefilled from `PREPRODUCTION_API_URL` in `docs/operations.md`), run the same bounded `curl` header probes on `/health`, `/`, `/docs`, `/questions`, `/question-themes` and `/this-page-does-not-exist`; probe HTTP version/TLS/remote IP on `/health`; probe `http://<host>/` with headers only → `evidence/live-<env>.txt`. Keep requests sequential and few and respect host rate limits.

- **Edge, transport and startup probes:** on the confirmed live host, GET `/.well-known/security.txt`, request `http://<host>/` with headers only, request a compressible response with `Accept-Encoding: br, gzip` and record the protocol version → `evidence/live-<env>.txt`; HSTS preload status is read on the public preload-list site; against the local build, start with one required setting emptied and record the exit code and log → `evidence/invalid-config.txt`.

## Manual verification procedures (goat-it-api)

A `manual` check is verified by a human following its criterion; the result, date, operator and artifact location are recorded in the run, otherwise the check is `⚠️ UNVERIFIED` with the reason. Every auditor procedure is read-only.

- Repository, provider and monitoring-account settings (custom push-protection patterns, Scorecard and badge, personal tokens, bus factor, monitors, alert delivery, heartbeat, expiry monitoring, spike protection, error-tracker project, retention and agreements): inspect the settings page or an export supplied by the maintainer; record names and pass/fail only.
- Deployment host and edge (proxy directives, deploy identity, key rotation, runtime limits, privileges, stop grace, heap limit): inspect the versioned definition or the maintainer-supplied configuration.
- Drills and records (rollback rehearsal, failure-mode exercises, overload, soak, load baseline, rotated secrets, transfer assessment, processing record, breach and erasure procedures): review the dated record produced outside the audit; never run load tests or trigger errors from the audit.
- Captured error events: the maintainer triggers a controlled non-production error and inspects the event; record only pass/fail per data category, never the payload.

## Safe command boundaries (goat-it-api)

- Run only read-only inspection, the evidence commands above, and profile scripts where explicitly authorized for evidence; never run `--fix`, installs, dependency updates, git mutations or GitHub mutations; all GitHub writes go through `git-operator`.
- Expected tool side effects are kept: `dist/`, coverage output and the tracked `tests/mutation/incremental/incremental.json`; never edit source, hand-edit generated artifacts or revert incremental state.
- Never read or print `.env` secrets; only allowed example files as documented. Never include secrets, tokens or personal data in evidence, reports or artifacts.
- API responses that may contain secret literals or untrusted free text must be collected with redaction parameters (for example `hide_secret=true` on secret-scanning alerts) and explicit `jq` allowlists; never persist raw secret fields, advisory descriptions, label descriptions, issue bodies or comment fields in evidence.
- The pack `audit/index.md` decision-doc mapping, category bundles and design triggers are the repository-specific profile for this evidence collection.
