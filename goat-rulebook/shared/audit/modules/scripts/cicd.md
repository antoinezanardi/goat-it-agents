# CICD — scripts module

## Repository script quality gates

- **[CICD-SHELL-SCRIPT-LINT-CI-SCOPED-SUPPRESSIONS] Tracked shell scripts are linted in CI with scoped suppressions** — Shell script static analysis runs in the lint job over every tracked shell script with sourced-file following and passes; the lint configuration contains only supported directives, and each intentional suppression is scoped with a reason.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1], [2], project: @decision
- **[CICD-SCRIPT-CONVENTION-LINT-PRECOMMIT-ENFORCEMENT] Script conventions are enforced in lint and pre-commit** — An automated script-convention check enforces the documented layout, header and colocation conventions and every script path referenced by package scripts, workflows, composite actions and container builds; it runs in lint and in pre-commit when scripts or the package manifest are staged.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[CICD-PIPELINE-LOGIC-DELEGATES-REPOSITORY-SCRIPTS] Long or embedded pipeline logic delegates to repository scripts** — Every workflow and composite-action run block that exceeds the documented length or embeds a heredoc or multi-line inline program delegates to a repository script; a single-line value extraction remains permitted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision

## Sources

[1] ShellCheck — manual and directive reference: https://github.com/koalaman/shellcheck/blob/master/shellcheck.1.md — fetched 2026-12-06
[2] ShellCheck — Directive reference: https://www.shellcheck.net/wiki/Directive — fetched 2026-12-06
[3] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
