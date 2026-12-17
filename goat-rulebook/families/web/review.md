## Web application stack defaults (web family)

These are generic web-family defaults. Repository-specific facts in `AGENTS.md`, `docs/architecture.md` and the repository's own docs are authoritative and extend or override them.

- **Layered architecture:** page → store → repository → server route → API. New files live in the correct directories (`components/domain` vs `components/shared`, `composables/core` vs `composables/domain` vs `composables/ui`); no rogue conventions; follow neighboring existing patterns.
- **Vue/Nuxt patterns:** SFCs use `script setup`; `<script>` comes before `<template>`; props and emits are preferred over global state; component prop/emit/slot types and constants live in colocated files.
- **Composables:** named `use*`, placed under `composables/<core|domain|ui>/<name>/`.
- **Stores:** Pinia with `defineStore(StoreNames.X, ...)`; async actions are wrapped in the shared async-action helper (`useAsyncAction`).
- **Repositories:** factory-function pattern; call internal server routes only, never the upstream API directly from the client.
- **Server handlers:** thin route file plus `*.handler.ts` holding the logic, schema validation and mapper usage.
- **Tests:** no `xit`, `it.skip` or `describe.skip`. Unit-test and acceptance-test files are audited against `audit/unit-tests.md` and `audit/acceptance-tests.md` when triggered.
- **i18n:** keys are consistent and added to `fr/` first; all supported locales are populated (at least placeholders). No hardcoded user-facing strings — always use `t()`.
- **Comments:** only two allowed forms exist in source files: the two-line justified lint-disable pair (`// Acceptable as <why>` followed by `// oxlint-disable-next-line <rule>`) and JSDoc on public API surfaces. Explanations, `// TODO` and section markers are violations.
- **No barrel exports:** `export { x } from "..."` and `export * from "..."` are forbidden; import from the source module.
- **Client secret isolation:** API key values and the `goat-it-api-key` header must never appear in `app/` code, client components or anything reachable from the client bundle; they are built server-side only (for example via the shared server fetch-options helper).
- **Unsafe patterns:** no `innerHTML`, `eval` or direct DOM manipulation; no hardcoded URLs that belong in configuration.
- **Config impact:** when `nuxt.config.ts` changes, check the change is appropriate; when a Vitest config module changes, check mock setup files/registrations are updated; when ESLint/Oxlint config changes, check rule consistency; when env files change, check every environment variable is accounted for.
- **Placement audit:** every created, edited or moved path is checked against `docs/architecture.md` and the repository's file-structure map (or consumer overlay); report owner, source/spec, types/constants, alias, dependency-direction or framework-discovery mismatches.
