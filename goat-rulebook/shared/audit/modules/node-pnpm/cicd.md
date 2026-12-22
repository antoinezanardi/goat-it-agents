# CICD — node-pnpm module

## Hooks and commit enforcement

- **[CICD-HOOK-INSTALL-OUTSIDE-CI-PROTECTED] Hooks are installed outside CI and never bypassed** — Git hooks are installed automatically by the post-install setup outside CI, an environment guard prevents installation in CI, and no repository path, documented workflow, script, agent command or commit instruction bypasses them; bypass appears only as a discouraged exception with its consequences stated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], project: @decision

## Sources

[1] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
[2] JavaScript & Node.js testing best practices: https://github.com/goldbergyoni/javascript-testing-best-practices (fetched 2026-11-04)
