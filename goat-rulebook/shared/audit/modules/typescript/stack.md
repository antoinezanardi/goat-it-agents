# STACK — typescript module

## Build and module system

- **[STACK-TYPECHECK-SCRIPT-DEFINED] Type checking runs as a documented gate** — The package defines a type-check script that runs the documented type checker without emitting output, stays separate from the build command and is a documented quality gate, whether or not the framework build type-checks.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], project: @decision

## Sources

[1] TypeScript native preview (`typescript-go`, `tsgo`): https://github.com/microsoft/typescript-go (fetched 2026-11-04)
[2] Nuxt — TypeScript (type-checking) — https://nuxt.com/docs/4.x/guide/concepts/typescript — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
