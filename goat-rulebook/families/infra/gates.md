## Infrastructure gate defaults (infra family)

These are generic infra-family gate defaults. Profile `scripts`/`qualityGate` and the repository's own gate docs are authoritative for exact commands and limits.

- **Makefile-driven local gates:** run the profile `qualityGate` targets sequentially, never in parallel. A combined "check" target is only for a final confirmation pass after the individual gates pass, not for the first pass.
- **Disposable containers only:** gate commands may use disposable local containers (Lint, Nginx syntax, Bash test suite, fail2ban) and local Compose configuration validation. Never run production/VPS commands, deploy/backup/restore/apply-nginx/health-check/sync-checkout/operations-audit scripts, Docker Compose up/down/pull/restart/rm, prune, or daemon restarts; never SSH to any server.
- **Bash test suite isolation:** when repository docs require a containerized test target, run script tests only through that target; never run repository test scripts directly on the host.
- **Lint:** ShellCheck and actionlint with the versions pinned by the repository's scripts; fix the script/workflow rather than adding broad disables or changing tool versions.
- **Nginx:** edge-policy guard plus syntax validation of the managed vhosts and shared snippets in a throwaway container; keep the repository's managed-vhost conventions and formatting.
- **Secrets:** gitleaks scans the working tree and history. A real finding is never allow-listed; remove it, advise rotation when real, and re-run. Fixtures must not look like real secrets.
- **CI-only workflow security audit:** when the repository defines a CI-only security audit (for example `zizmor`), report it as "not run locally — CI only (not guessed)"; never guess its result and never claim it passed locally.
- **Environment prerequisites:** missing Docker daemon, missing tools (for example `jq`, `openssl`, `python3`) or a fix that needs the user marks that gate `⏭️ not run` with the reason; overall status is `FAIL` unless the user explicitly waives it.
- **Tool behavior:** when fixing Nginx directives, Docker Compose fields, actionlint/ShellCheck rules, gitleaks configuration or GitHub Actions behavior, dispatch `docs-fetcher` for that one tool and cite its summary; otherwise report the point `⚠️ UNVERIFIED`.
