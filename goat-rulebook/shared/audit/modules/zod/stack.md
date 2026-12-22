# STACK — zod module

## Zod

- **[STACK-ZOD-COERCION-TRAPS] Schema coercion traps are avoided** — String inputs carrying booleans (environment variables, query parameters, cookie values) are parsed with a string-boolean parser or an explicit enum, because generic boolean coercion parses "false" as `true`; numeric coercion is never applied to values that may be empty strings without a guard, since an empty string silently coerces to `0` (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [2], [3], project: @decision
- **[STACK-NO-DEPRECATED-ZOD-APIS] No deprecated Zod 4 APIs** — Code uses no API that Zod 4 deprecated or removed: the string-format method forms, schema merging, the strict and passthrough object methods, object modes, composition methods, native enums, the `message` parameter, the error formatting helpers, manual issue addition and promise schemas (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [1], [4], [3]

## Sources

[1] Zod — Defining schemas: https://zod.dev/api (fetched 2026-11-04)
[2] Zod — v4 migration guide: https://zod.dev/v4/changelog (fetched 2026-11-04)
[3] Zod — API (coercion, stringbool, catch) — https://github.com/colinhacks/zod/blob/v4.6.7/packages/docs/content/api.mdx — fetched 2026-10-31 (zod 4.6)
[4] Zod — Migration guide / v4 changelog (deprecations) — https://github.com/colinhacks/zod/blob/v4.6.7/packages/docs/content/v4/changelog.mdx — fetched 2026-10-31 (zod 4.6)
