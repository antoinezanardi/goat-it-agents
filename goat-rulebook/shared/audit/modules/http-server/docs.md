# DOCS — http-server module

## README and onboarding

- **[DOCS-FRESH-CLONE-REACHES-RUNNING-APP] Fresh clone reaches a running app** — Following only the README on an isolated fresh clone yields a working development server on the documented host and port; every prerequisite, local service start and lifecycle command, service address matching the local service definition and environment example, environment file and one-time acceptance-test preparation is written down, with no undocumented manual step.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2]

## Environment documentation

- **[DOCS-ENV-VARIABLES-DOCUMENTED] Every environment variable is documented** — Every variable in the example environment file carries a purpose comment, the example or the documented operator guide states for each variable whether it is required, its default, its unit and allowed values where relevant and whether it is a secret, and any container run example in the README lists exactly the variables required at runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision

## Sources

[1] GitHub Docs — About the repository README file: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes (fetched 2026-11-04)
[2] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
