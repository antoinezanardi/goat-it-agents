# CICD — sonarcloud module

## CI completeness

- **[CICD-SONAR-SAME-COMMIT-COVERAGE] Sonar analyses coverage from the same commit** — The static-analysis service reads the coverage report produced by the same workflow run through an artifact or job dependency, never a cache restored through a broad key prefix that can return another workflow run's or branch's coverage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], project: @decision

## Sources

[1] GitHub Docs: Dependency caching reference — https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching — fetched 2026-12-22 (live docs; cache key matching, restore-keys prefix matching and branch/tag cache scope)
[2] GitHub Docs: Workflow artifacts — https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts — fetched 2026-12-22 (live docs; artifacts produced during a workflow run and shared with another job in the same workflow)
