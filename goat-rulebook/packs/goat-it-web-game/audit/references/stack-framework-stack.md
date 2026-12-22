# STACK — Framework & stack correctness

Correct use of the framework and library APIs the product is built on: Nuxt 4 data fetching and SSR lifecycle, Nuxt configuration, error pages and route rules, Vue 3.5 reactivity under SSR, Pinia 4 setup stores, VueUse, Nuxt UI, the `@nuxtjs/i18n` module configuration, Nitro/h3 v1 server helpers, Nuxt Content 3, the `@sentry/nuxt` 11 SDK wiring, the `@vite-pwa/nuxt` module API, Zod 4 schema APIs, and deprecations across the stack. A check here fails when code or configuration misuses a documented API contract or relies on a deprecated, removed or version-specific behavior of the installed version, whatever the user-facing consequence.

The professional bar is code and configuration that follow the documented contract of every installed version, with no deprecated or removed API, no per-request state leaking across SSR requests and no build diagnostic left unexplained.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** security consequences (CSP, XSS, error leakage, secrets in bundle) → SEC · performance consequences (bundle size, lazy hydration, payload weight, duplicate requests measured at runtime) → PERF · accessibility consequences (accessible names, focus) → A11Y · translation quality, locale parity, locale cache keys, browser-language detection → I18N · Sentry data collection and PII → PRIV · runtimeConfig declaration, Node runtime version, container config → PLAT · timeouts, retries, cancellation, unknown-key policy → REL · store mutation boundary and presentation-agnostic stores → ARCH · TypeScript strictness, lint, store definition shape, silent `catch` → CODE · precache, manifest, update strategy → PWA · dependency vulnerabilities and update bots → SUP. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Nuxt data fetching and SSR](#1-nuxt-data-fetching-and-ssr)
- [2. Pinia](#2-pinia)
- [3. VueUse](#3-vueuse)
- [4. Nuxt UI](#4-nuxt-ui)
- [5. Nuxt I18n module configuration](#5-nuxt-i18n-module-configuration)
- [6. Nuxt Content](#6-nuxt-content)
- [7. Sentry SDK](#7-sentry-sdk)
- [8. PWA module](#8-pwa-module)
- [9. Stack currency and deprecations](#9-stack-currency-and-deprecations)
- [Sources](#sources)

## 1. Nuxt data fetching and SSR

- **[STACK-STORE-ACTIONS-IN-CALLONCE] Store population runs once per render** — Store-populating actions called from setup run once per server render through the framework's run-once mechanism and refresh on every client-side navigation only where data must refresh; one-time side effects never run inside an async-data handler, which only returns data (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/pages/**` · Src: [1], [5]

## 2. Pinia

- **[STACK-SETUP-STORE-SHAPE] Setup stores expose all of their state** — Each setup store returns all of its state without private state and without read-only wrapping, both of which break SSR hydration, devtools and plugins; the store reset operation is called only on stores that define their own, since setup stores have none built in (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**/*.store.ts` · Src: [2], project: docs/architecture.md §4.3
- **[STACK-USESTORE-BEFORE-AWAIT] Stores are resolved before any await** — In store actions and async composables, every store lookup happens before the first `await`, because a later lookup can bind the wrong Pinia instance during SSR (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**`, `app/composables/**` · Src: [3]
- **[STACK-STORE-STATE-STORETOREFS] Store state keeps reactivity when destructured** — Store state and getters are destructured only through the reactivity-preserving helper, while actions are destructured from the store itself, because destructuring state or getters directly from the store loses reactivity (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/composables/**` · Src: [2]
- **[STACK-SKIPHYDRATE-CLIENT-STATE] Client-only store state skips hydration** — When a setup store returns state that must not be hydrated from the server payload (for example browser-storage-backed state), that property is excluded from hydration (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**/*.store.ts` · Src: [4]
- **[STACK-PINIA-MODULE-WIRING] Pinia module wiring matches the store layout** — The Pinia module configuration covers nested store directories, because only top-level store files are auto-imported by default, and the package manifest declares the devtools API peer dependency that Pinia no longer installs (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [5], [6]

## 3. VueUse

- **[STACK-SSR-WIDTH-MEDIA-QUERIES] Media queries get an SSR width** — Media-query and breakpoint helpers in SSR-rendered components are given a server-side width, because otherwise server and client render different branches (verified: @vueuse/core 15.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/composables/**` · Src: [7], [8]
- **[STACK-USESTORAGE-EXPLICIT-IMPORT] Browser storage helper is imported explicitly** — App code that needs the VueUse storage helper imports it explicitly from the VueUse package, because in Nuxt the auto-imported helper of the same name is the server storage API (verified: @vueuse/core 15.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**` · Src: [9]

## 4. Nuxt UI

- **[STACK-UAPP-WRAPS-APP] Root component provides the UI providers** — The root app component wraps the layout and page content in the UI library's app provider, and every component that raises toasts, shows tooltips or opens programmatic overlays renders inside it (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/App.vue` · Src: [10]
- **[STACK-DYNAMIC-COMPONENTS-DETECTED] Dynamic UI components are detected** — With component detection enabled, every UI-library component reached only dynamically is declared for detection, because otherwise its theme CSS is not generated (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/**/*.vue` · Src: [11]

## 5. Nuxt I18n module configuration

- **[STACK-NO-AVOIDABLE-I18N-CONFIG] Vue I18n options avoid a runtime config file** — Vue I18n runtime options live in a separate runtime config file only when they need non-serializable runtime values; that file is loaded on every request and adds server latency, so everything else the module supports stays in the module configuration (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/**` · Src: [13], [12]
- **[STACK-PORTABLE-LOCALE-LOADERS] Locale loaders use portable APIs only** — A dynamic locale loader uses only APIs available on both server and browser; Nuxt app composables are called directly in the locale file, not through an imported helper, and no loader reads server-only resources (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/**` · Src: [14]

## 6. Nuxt Content

- **[STACK-CONTENT-SERVER-QUERIES-EVENT] Server content queries pass the event** — When server code queries a content collection, it passes the request event as the first argument; the event-less form is for Vue code only (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/**` · Src: [15]
- **[STACK-NO-CONTENT-V2-APIS] No removed Content v2 APIs are used** — Code uses none of the APIs removed in Nuxt Content v3: the v2 query and navigation functions, the v2 document, list, navigation and query components, the `_path` field and the directory-level configuration file (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**`, `content/**` · Src: [16]

## 7. Sentry SDK

- **[STACK-NO-LEGACY-SENTRY-BOOTSTRAP] No legacy monitoring server bootstrap** — No legacy server instrumentation file exists in the public directory and no start command preloads the monitoring server config, because the module bundles it into the server build and it initializes itself (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `package.json`, `Dockerfile`, `sentry.*.config.ts` · Src: [17], [28]
- **[STACK-SENTRY-CONFIG-SPLIT] Monitoring config files and module options are split** — The monitoring server config reads its settings from the process environment, because it initializes before runtime configuration is available, while the client config may read public runtime configuration; runtime SDK options are passed to initialization in those two files, and the module configuration keeps only module and build options (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts` · Src: [18]

## 8. PWA module

- **[STACK-PWA-ACCESS-UNDEFINED-SAFE] PWA module access tolerates absence** — Every read of the PWA module's injected API guards against its absence, because it is undefined when PWA is disabled and in development unless development mode is enabled, and its features are unavailable when plugin registration is off (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**` · Src: [19], [20]

## 9. Stack currency and deprecations

- **[STACK-CLEAN-BUILD-DIAGNOSTICS] Build, boot and test runs print no deprecation diagnostics** — A production build, a development start and an acceptance run print no deprecation warning or diagnostic code from the framework, its modules, libraries or compiler; each one is resolved or recorded as a decision (verified: nuxt 4.6, pinia 4.1).
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [27], [26], [25], [24], [23], [22], [21]

## Sources

[1] Nuxt — callOnce — https://nuxt.com/docs/4.x/api/utils/call-once — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[2] Pinia — Defining a Store — https://pinia.vuejs.org/core-concepts/ — fetched 2026-10-31 (pinia 4.1, docs v4 branch)
[3] Pinia — Composing Stores — https://pinia.vuejs.org/cookbook/composing-stores.html — fetched 2026-10-31 (pinia 4.1, docs v4 branch)
[4] Pinia — Dealing with Composables (skipHydrate) — https://pinia.vuejs.org/cookbook/composables.html — fetched 2026-10-31 (pinia 4.1, docs v4 branch)
[5] Pinia — Nuxt (callOnce, auto imports, storesDirs) — https://pinia.vuejs.org/ssr/nuxt.html — fetched 2026-10-31 (pinia 4.1, @pinia/nuxt 1.0)
[6] Pinia — @pinia/nuxt ModuleOptions — https://pinia.vuejs.org/api/%40pinia/nuxt/interfaces/ModuleOptions.html — fetched 2026-10-31 (@pinia/nuxt 1.0)
[7] VueUse — useMediaQuery (SSR) — https://vueuse.org/core/useMediaQuery/ — fetched 2026-10-31 (@vueuse/core 15.0)
[8] VueUse — useBreakpoints (ssrWidth) — https://vueuse.org/core/useBreakpoints/ — fetched 2026-10-31 (@vueuse/core 15.0)
[9] VueUse — useStorage (Nuxt auto-import note) — https://vueuse.org/core/useStorage/ — fetched 2026-10-31 (@vueuse/core 15.0)
[10] Nuxt UI — App component — https://ui.nuxt.com/docs/components/app — fetched 2026-10-31 (@nuxt/ui 4.12)
[11] Nuxt UI — Installation, Nuxt (experimental.componentDetection) — https://ui.nuxt.com/docs/getting-started/installation/nuxt — fetched 2026-10-31 (@nuxt/ui 4.12)
[12] @nuxtjs/i18n — Options — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/04.api/00.options.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[13] @nuxtjs/i18n — Vue I18n Configuration (i18n.config.ts per request) — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/01.getting-started/03.vue-i18n.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[14] @nuxtjs/i18n — defineI18nLocale — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/06.composables/11.define-i18n-locale.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[15] Nuxt Content — queryCollection (server usage) — https://content.nuxt.com/docs/utils/query-collection — fetched 2026-10-31 (@nuxt/content 3.16)
[16] Nuxt Content — Migration from v2 — https://content.nuxt.com/docs/getting-started/migration — fetched 2026-10-31 (@nuxt/content 3.16)
[17] Sentry JavaScript SDK — MIGRATION.md (v10 to v11) — https://github.com/getsentry/sentry-javascript/blob/11.9.0/MIGRATION.md — fetched 2026-10-31 (@sentry/nuxt 11.9)
[18] Sentry — Nuxt manual setup — https://docs.sentry.io/platforms/javascript/guides/nuxt/manual-setup/ — fetched 2026-10-31 (@sentry/nuxt 11.9)
[19] Vite PWA — Nuxt framework guide ($pwa, registerPlugin) — https://github.com/vite-pwa/docs/blob/main/frameworks/nuxt.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1)
[20] Vite PWA — Development (devOptions) — https://github.com/vite-pwa/docs/blob/main/guide/development.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1)
[21] Pinia — CHANGELOG (4.0.0 breaking changes, 4.1.0) — https://github.com/vuejs/pinia/blob/v4/packages/pinia/CHANGELOG.md — fetched 2026-10-31 (pinia 4.1)
[22] Nuxt — B5001 (missing compatibilityDate) — https://nuxt.com/docs/4.x/errors/b5001 — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[23] SWC — Compilation configuration: https://swc.rs/docs/configuration/compilation (fetched 2026-11-04)
[24] nestjs-zod — README: https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04)
[25] Mongoose — Migrating from 8.x to 9.x: https://mongoosejs.com/docs/migrating_to_9.html (fetched 2026-11-04)
[26] Fastify — V5 migration guide: https://fastify.dev/docs/latest/Guides/Migration-Guide-V5/ (fetched 2026-11-04)
[27] NestJS — Lifecycle events: https://docs.nestjs.com/fundamentals/lifecycle-events (fetched 2026-11-04)
[28] sentry-javascript — MIGRATION.md (v10 to v11) — https://github.com/getsentry/sentry-javascript/blob/11.6.0/MIGRATION.md — fetched 2026-10-31 (tag 11.6.0; library @sentry/nuxt 11.9)
