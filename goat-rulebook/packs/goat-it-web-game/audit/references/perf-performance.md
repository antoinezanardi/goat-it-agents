# PERF — Performance

Loading, rendering and runtime performance of the Goat It web game across its server-rendered pages: Core Web Vitals budgets and measurement, client JavaScript and CSS cost (route chunks, lazy components and hydration, scoped heavy libraries and the in-browser content database), fonts, images, SSR payload size and Vue reactivity cost, interaction responsiveness and animation, HTTP caching and compression of served assets, back/forward cache eligibility, server response time, memory growth during long game sessions, and web sustainability.

The professional bar is a fast, stable and responsive game on mid-range mobile devices: measured against the documented budgets in the lab and in the field, guarded in CI against regressions, and free of avoidable client cost.

**Decision doc:** `docs/performance.md` (section `## GOAT audit decisions`: budgets, measured pages, interaction scenarios, sustainability goals).

**Not in this category:** hydration mismatch causes, `$fetch` in `<script setup>`, `useAsyncData` key consistency → STACK · service-worker precache scope and browser support baseline → PWA · reduced motion → A11Y · animation durations, loading states and perceived performance → UX · upstream timeouts and retries → REL · reverse-proxy configuration → PLAT · security headers and CSP → SEC. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. JavaScript cost](#1-javascript-cost)
- [2. CSS & fonts](#2-css--fonts)
- [3. Server performance](#3-server-performance)
- [Sources](#sources)

## 1. JavaScript cost

- **[PERF-ANIMATION-LIB-NOT-INITIAL] Animation library absent from initial graph** — In the built client, the animation library code lives only in a dynamically imported chunk; neither the entry chunk nor the modulepreload set of the home page contains it.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: high · Look: `app/composables/core/useGsap/**` · Src: [1], [2]
- **[PERF-ANIMATION-LIB-SINGLE-LOADER] Animation library loaded through one loader** — No runtime import of the animation library exists outside its single documented loader unit; other files use type-only imports and obtain the instance through that loader.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**` · Src: [1], [2], project: docs/architecture.md §4.5
- **[PERF-SENTRY-CLIENT-SCOPED] Client monitoring SDK is scoped** — The client error-monitoring init imports no replay, browser-tracing or profiling integration unless a documented decision accepts their bundle cost (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.client.config.ts`, `shared/utils/helpers/sentry/**` · Src: [5], project: docs/performance.md
- **[PERF-CONTENT-DB-CONTENT-PAGES] Content client database confined to content pages** — Content collection queries run in server-rendered data fetching on content pages only; no component rendered on the home or game pages queries the content collection, because the first client-side query downloads the full database dump and starts an in-browser WASM database (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**`, `content.config.ts` · Src: [3]
- **[PERF-NO-CONTENT-DUMP-GAME] No content dump on game flows** — Loading the home and game pages and navigating between them triggers no content database dump or `.wasm` download in the network log.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3]

## 2. CSS & fonts

- **[PERF-UI-CSS-USED-COMPONENTS] UI library CSS limited to used components** — The UI library generates CSS only for the components (and their dependencies) the source uses (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [4]
- **[PERF-THEME-COLOR-ALIASES-TRIMMED] Theme colour aliases trimmed** — The configured theme colour aliases are limited to those the app uses, because each alias generates a full set of shades in component themes (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `nuxt.config.ts`, `app/app.config.ts` · Src: [4]

## 3. Server performance

- **[PERF-SERVER-CACHES-BOUNDED] Every server cache has a TTL and size cap** — Every in-process server map or cache has a TTL and a size cap; no map grows without bound with request input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/**`, `server/middleware/**` · Src: [6]

## Sources

[1] Code-split JavaScript — https://web.dev/learn/performance/code-split-javascript — fetched 2026-10-31 (last updated 2023-12-04)
[2] Vue Performance — https://vuejs.org/guide/best-practices/performance.html — fetched 2026-10-31 (vue 3.5.44)
[3] Nuxt Content database (WASM SQLite in browser) — https://content.nuxt.com/docs/advanced/database — fetched 2026-10-31 (@nuxt/content 3.16.2)
[4] Nuxt UI installation options (componentDetection, theme.colors) — https://ui.nuxt.com/docs/getting-started/installation/nuxt — fetched 2026-10-31 (@nuxt/ui 4.12.0)
[5] Sentry Nuxt tree shaking — https://docs.sentry.io/platforms/javascript/guides/nuxt/configuration/tree-shaking/ — fetched 2026-10-31 (@sentry/nuxt 11.9.0)
[6] Optimize Time to First Byte — https://web.dev/articles/optimize-ttfb — fetched 2026-10-31 (last updated 2025-11-28)
