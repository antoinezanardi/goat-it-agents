## Infrastructure and shell stack defaults (infra family)

These are generic infra-family defaults. Repository-specific facts in `AGENTS.md`, `docs/architecture.md` and the repository's own docs are authoritative and extend or override them.

- **Bash:** scripts use `set -euo pipefail`, source the repository's shared shell library and stay ShellCheck-clean.
- **Formatting:** follow the repository EditorConfig (2-space indent, LF, final newline); vhosts keep their imported 4-space formatting; `Makefile` uses tabs.
- **Commits:** Conventional Commits (`feat(scripts):`, `fix(scripts):`, `ci:`, `docs:`).
- **Documentation:** behavior changes update `README.md`, the relevant `docs/*` guides and `scripts/README.md`; a new or changed agent capability updates `AGENTS.md` and the affected `.opencode/` file together.
- **No speculative host installation:** `host/` files are references only; no script or workflow applies them.
- **Static review only:** never run `make`, ShellCheck, actionlint, gitleaks, `nginx -t`, `docker`, the test suite, repository scripts, deploys, backups, restores, Nginx apply, health-checks, sync-checkout or operations-audit scripts; never SSH to the VPS. Use the read/glob/grep tools or `git grep` for searching. A claim you cannot verify statically is `⚠️ unverified`, never asserted.
- **Public repository secrecy:** no secrets, real environment values, host addresses, private keys or production data; no `.env` files tracked; env examples contain placeholders only (secret variables are placeholders and public origin variables carry the public origin).
- **Secret-scanning fixtures:** fixtures must look like fixtures (`CHANGE_ME`, `*.invalid`, runtime-generated values); never add an allow-list to silence a finding.
- **Deploy output hygiene:** deploy scripts never print secret values; audit logs hold variable names only; public CI logs and artifacts contain no secret values.
- **CI workflow hygiene:** `${{ }}` stays out of `run:` bodies — expressions pass through `env:` or `with:`; actions are pinned by full commit SHA and dependency updates own the pins; deploy jobs are gated to the protected branch and an explicit enable variable; workflows are audited for security issues in CI.
- **Deploy safety:** a pull request never touches the VPS itself; destructive or live-data operations require explicit guards, safe dry-run paths and verified backups/restores; deployed scripts validate secret-file permissions and placeholders before acting.
- **Shared invariants:** ports, container/project names, vhosts, managed Nginx lists and environment constants live in one shared source of truth (`scripts/lib/common.sh`) and every generated or managed file updates together.
