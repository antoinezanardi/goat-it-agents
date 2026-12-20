# STACK — Framework & stack correctness

Correct use of the framework and library APIs the product is built on: Nuxt 4 data fetching and SSR lifecycle, Nuxt configuration, error pages and route rules, Vue 3.5 reactivity under SSR, Pinia 4 setup stores, VueUse, Nuxt UI, the `@nuxtjs/i18n` module configuration, Nitro/h3 v1 server helpers, Nuxt Content 3, the `@sentry/nuxt` 11 SDK wiring, the `@vite-pwa/nuxt` module API, Zod 4 schema APIs, and deprecations across the stack. A check here fails when code or configuration misuses a documented API contract or relies on a deprecated, removed or version-specific behavior of the installed version, whatever the user-facing consequence.

The professional bar is code and configuration that follow the documented contract of every installed version, with no deprecated or removed API, no per-request state leaking across SSR requests and no build diagnostic left unexplained. Platinum aims (section 15) add a target beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** security consequences (CSP, XSS, error leakage, secrets in bundle) → SEC · performance consequences (bundle size, lazy hydration, payload weight, duplicate requests measured at runtime) → PERF · accessibility consequences (accessible names, focus) → A11Y · translation quality, locale parity, locale cache keys, browser-language detection → I18N · Sentry data collection and PII → PRIV · runtimeConfig declaration, Node runtime version, container config → PLAT · timeouts, retries, cancellation, unknown-key policy → REL · store mutation boundary and presentation-agnostic stores → ARCH · TypeScript strictness, lint, store definition shape, silent `catch` → CODE · precache, manifest, update strategy → PWA · dependency vulnerabilities and update bots → SUP. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Nuxt data fetching and SSR](#1-nuxt-data-fetching-and-ssr)
- [2. Nuxt configuration](#2-nuxt-configuration)
- [3. Errors and route rules](#3-errors-and-route-rules)
- [4. Vue reactivity and SSR](#4-vue-reactivity-and-ssr)
- [5. Pinia](#5-pinia)
- [6. VueUse](#6-vueuse)
- [7. Nuxt UI](#7-nuxt-ui)
- [8. Nuxt I18n module configuration](#8-nuxt-i18n-module-configuration)
- [9. Nitro and h3](#9-nitro-and-h3)
- [10. Nuxt Content](#10-nuxt-content)
- [11. Sentry SDK](#11-sentry-sdk)
- [12. PWA module](#12-pwa-module)
- [13. Zod](#13-zod)
- [14. Stack currency and deprecations](#14-stack-currency-and-deprecations)
- [15. Platinum aims](#15-platinum-aims)
- [Sources](#sources)

## 1. Nuxt data fetching and SSR

- **[STACK-SSR-DATA-NOT-BARE-FETCH] SSR data is transferred to the client** — Data rendered during SSR is loaded through a framework mechanism that transfers state to the client; no unmanaged request runs in a component setup, a composable body or a plugin, because it would run again during hydration (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/composables/**`, `app/plugins/**` · Src: [3]
- **[STACK-SSR-REQUEST-AWARE-FETCH] Internal SSR calls forward the request context** — Code that calls the app's internal API routes during SSR uses the framework's request-aware fetcher, so request headers such as the cookie and the language preference reach the server route; hop-by-hop headers are stripped by design (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**`, `app/repositories/**` · Src: [2], project: docs/architecture.md §4.4
- **[STACK-SHARED-ASYNC-KEYS-SHARE-OPTIONS] Shared async-data keys share their options** — Async-data calls that use the same explicit key pass identical data-shaping options (handler, transform, cache lookup and default); only execution-timing options differ, and shared-key calls with custom options live in one composable (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**`, `app/composables/**` · Src: [1], [10]
- **[STACK-REACTIVE-ASYNC-KEYS] Reactive inputs produce reactive keys** — An async-data key that depends on reactive input (locale, route parameter, filter) is itself reactive, so each input value is stored and refetched separately; a key built once from the current value keeps one key for different payloads (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**` · Src: [1], [10]
- **[STACK-ASYNC-HANDLERS-DEFINED-VALUE] Async-data handlers return a defined value** — No async-data handler resolves `undefined` or `null` (for example an absent content query result); absence maps to an explicit empty value, because an undefined result lets the request run again on the client (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**` · Src: [1]
- **[STACK-STORE-ACTIONS-IN-CALLONCE] Store population runs once per render** — Store-populating actions called from setup run once per server render through the framework's run-once mechanism and refresh on every client-side navigation only where data must refresh; one-time side effects never run inside an async-data handler, which only returns data (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/pages/**` · Src: [4], [26]
- **[STACK-SHALLOW-DATA-NOT-MUTATED] Shallow async data is replaced, not mutated** — No code mutates nested properties of async-data `data` and expects reactivity: the value is shallow by default, so code replaces the whole value or opts in to deep reactivity (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**`, `app/composables/**` · Src: [1], [10]
- **[STACK-SSR-STATE-USESTATE] SSR-shared state uses the framework state API** — Cross-component state that must survive SSR and hydration uses the framework's SSR-safe shared state with a key from the documented state-name set and holds only JSON-serializable values (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**` · Src: [5], [6]
- **[STACK-COMPOSABLES-VALID-CONTEXT] Composables run in a valid context** — Nuxt and Vue composables are called synchronously inside setup, a Nuxt plugin or route middleware; they never run at module scope or after an `await` outside those contexts, where the Nuxt instance is unavailable (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/**`, `app/stores/**`, `app/utils/**` · Src: [7]
- **[STACK-PLUGIN-LOADING-DECLARED] Plugin loading strategy is declared** — Nuxt app plugins load sequentially by default; an async plugin that no later plugin depends on is declared parallel, every plugin dependency is declared explicitly, plugin declarations are static, and browser-only plugins are marked client-only (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/plugins/**` · Src: [8]

## 2. Nuxt configuration

- **[STACK-COMPATIBILITY-DATE-DELIBERATE] Compatibility date is set and reviewed** — The framework configuration sets a compatibility date in `YYYY-MM-DD` form, and a change to that date comes with a review of the Nitro and module behavior defaults it opts into (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [11]
- **[STACK-COMPATIBILITY-VERSION-PINNED] Compatibility version stays on the documented major** — The framework compatibility version equals the documented compatibility version; the next-major testing switch, which flips framework defaults, is enabled only by a dedicated migration recorded as a documented decision (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [10], project: docs/architecture.md §9.2
- **[STACK-EXPERIMENTAL-FLAGS-JUSTIFIED] Experimental flags exist and are justified** — Every experimental flag set in the framework or module configuration exists in the installed version and has a recorded reason and removal trigger in the owning doc, because experimental features can be removed or modified (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `nuxt.config.ts` · Src: [12]
- **[STACK-RUNTIME-CONFIG-ACCESS] Runtime code reads deployment settings through runtime config** — App and Nitro runtime code reads deployment settings through the framework's runtime configuration, never directly from the process environment, so environment overrides apply; the app config holds only non-environment, build-time values and reads no process environment, and build-time reads in the framework configuration and the documented monitoring server config exception are exempt (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**`, `server/**` · Src: [9]
- **[STACK-TYPECHECK-SCRIPT-DEFINED] Type checking runs as a documented gate** — The framework type-checks neither development nor build by default, so the package defines a type-check script and it is a documented quality gate (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `nuxt.config.ts` · Src: [13], project: AGENTS.md

## 3. Errors and route rules

- **[STACK-ERROR-PAGE-CONTRACT] Error page follows the framework contract** — When an app-level error page exists, it sits where the framework requires it, receives the framework error object as its single prop, does not use page metadata, and renders the current error status fields rather than the legacy ones (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue` · Src: [14]
- **[STACK-ERROR-CUSTOM-FIELDS-IN-DATA] App errors carry custom fields in data** — App-side error creation and display pass the standard status fields and put any custom field under the error's `data` payload, because other custom fields are dropped (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/**` · Src: [14]
- **[STACK-ERROR-BOUNDARY-CLIENT-ONLY] Error boundary is treated as client-only** — When an error boundary component is used, it contains only client-side errors of its default slot; SSR and data errors are handled through async-data error state or the error page, not assumed to be caught by the boundary (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/**/*.vue` · Src: [15]
- **[STACK-ROUTE-RULES-SWR-TTL-LAYOUTS] SWR route rules carry a TTL and layouts exist** — No route rule enables stale-while-revalidate caching without a max-age: every SWR-cached route sets a TTL in seconds, and every route-rule layout value is `false` or the name of a registered layout (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [16]

## 4. Vue reactivity and SSR

- **[STACK-NO-MODULE-SCOPE-STATE] No module-scope reactive state on the server** — No reactive state or mutable collection is created at module scope in code that runs on the server, because module singletons persist across requests and leak one visitor's state into another (cross-request state pollution); state lives in SSR-safe shared state, the store layer or per-call scope (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/**`, `app/utils/**`, `shared/**` · Src: [18], [6]
- **[STACK-BROWSER-APIS-CLIENT-ONLY] Browser APIs and client effects run only on the client** — Browser globals are reached only in client-only hooks, client-only plugins or behind a client guard, never at module scope or in the synchronous setup body; timers, subscriptions and global listeners are likewise created client-side, because unmount hooks never run during SSR (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/composables/**`, `app/utils/**` · Src: [18]
- **[STACK-DETERMINISTIC-SERVER-RENDER] Server render is deterministic** — Rendered output never depends on values that differ between server and client (random values, the current time, timezone-dependent formatting, viewport size); such parts render after mount, client-only or from a seed shared through the payload, and templates never produce markup the HTML parser rewrites; loading each public page in each locale in development, then completing one game turn, logs no hydration mismatch warning (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue` · Src: [18]
- **[STACK-WATCHERS-SYNCHRONOUS] Watchers are created synchronously** — Watchers are created synchronously during setup; a watcher created in an async callback or after an `await` is not bound to its owner and is stopped manually through its returned handle (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/composables/**` · Src: [19]
- **[STACK-TEMPLATE-REF-ARRAYS-UNORDERED] Template-ref arrays are not assumed ordered** — Code reading the element array a template ref produces inside a loop does not rely on it matching the source array order, which Vue does not guarantee; it maps elements by key or data attribute (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/**/*.vue` · Src: [20]

## 5. Pinia

- **[STACK-SETUP-STORE-SHAPE] Setup stores expose all of their state** — Each setup store returns all of its state without private state and without read-only wrapping, both of which break SSR hydration, devtools and plugins; the store reset operation is called only on stores that define their own, since setup stores have none built in (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**/*.store.ts` · Src: [22], project: docs/architecture.md §4.3
- **[STACK-USESTORE-BEFORE-AWAIT] Stores are resolved before any await** — In store actions and async composables, every store lookup happens before the first `await`, because a later lookup can bind the wrong Pinia instance during SSR (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**`, `app/composables/**` · Src: [23]
- **[STACK-STORE-STATE-STORETOREFS] Store state keeps reactivity when destructured** — Store state and getters are destructured only through the reactivity-preserving helper, while actions are destructured from the store itself, because destructuring state or getters directly from the store loses reactivity (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/composables/**` · Src: [22]
- **[STACK-SKIPHYDRATE-CLIENT-STATE] Client-only store state skips hydration** — When a setup store returns state that must not be hydrated from the server payload (for example browser-storage-backed state), that property is excluded from hydration (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**/*.store.ts` · Src: [25]
- **[STACK-PINIA-MODULE-WIRING] Pinia module wiring matches the store layout** — The Pinia module configuration covers nested store directories, because only top-level store files are auto-imported by default, and the package manifest declares the devtools API peer dependency that Pinia no longer installs (verified: pinia 4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [26], [27]

## 6. VueUse

- **[STACK-SSR-WIDTH-MEDIA-QUERIES] Media queries get an SSR width** — Media-query and breakpoint helpers in SSR-rendered components are given a server-side width, because otherwise server and client render different branches (verified: @vueuse/core 15.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/composables/**` · Src: [29], [30]
- **[STACK-USESTORAGE-EXPLICIT-IMPORT] Browser storage helper is imported explicitly** — App code that needs the VueUse storage helper imports it explicitly from the VueUse package, because in Nuxt the auto-imported helper of the same name is the server storage API (verified: @vueuse/core 15.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**` · Src: [31]

## 7. Nuxt UI

- **[STACK-UAPP-WRAPS-APP] Root component provides the UI providers** — The root app component wraps the layout and page content in the UI library's app provider, and every component that raises toasts, shows tooltips or opens programmatic overlays renders inside it (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/App.vue` · Src: [32]
- **[STACK-DYNAMIC-COMPONENTS-DETECTED] Dynamic UI components are detected** — With component detection enabled, every UI-library component reached only dynamically is declared for detection, because otherwise its theme CSS is not generated (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/**/*.vue` · Src: [33]

## 8. Nuxt I18n module configuration

- **[STACK-NO-AVOIDABLE-I18N-CONFIG] Vue I18n options avoid a runtime config file** — Vue I18n runtime options live in a separate runtime config file only when they need non-serializable runtime values; that file is loaded on every request and adds server latency, so everything else the module supports stays in the module configuration (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/**` · Src: [35], [34]
- **[STACK-STRICT-MESSAGE-EXPLICIT] Strict message compilation is explicit** — Strict message compilation is enabled explicitly, because with the default, HTML in static locale files read by the server build is only a build warning; disabling it comes with HTML escaping enabled (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [34]
- **[STACK-PORTABLE-LOCALE-LOADERS] Locale loaders use portable APIs only** — A dynamic locale loader uses only APIs available on both server and browser; Nuxt app composables are called directly in the locale file, not through an imported helper, and no loader reads server-only resources (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/**` · Src: [36]

## 9. Nitro and h3

- **[STACK-VALIDATED-READS-THROWING] Validated reads throw on invalid input** — Validated request-body and query reads receive a validator that throws on invalid input, never a bare schema object or a non-throwing parse result, because h3 v1 fails validation only on a thrown error or `false`; every such read is awaited (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**`, `server/api/**` · Src: [37], [38]
- **[STACK-CACHED-OUTPUT-VARIES] Cached server output varies on its inputs** — When a cached route or function serves request-dependent output (for example the locale cookie or language preference), its cache declares the request headers it varies on, because all other request headers are dropped when handling cached responses (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/**`, `nuxt.config.ts` · Src: [40]
- **[STACK-NUXT-SERVER-IMPORTS-CONSISTENT] Server imports do not mix sources** — When a server file imports helpers from the Nuxt server entry (Nuxt 4.6+), its event handler definition comes from the same entry, because mixing it with the h3 auto-import fails at runtime (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/**` · Src: [10]

## 10. Nuxt Content

- **[STACK-CONTENT-SERVER-QUERIES-EVENT] Server content queries pass the event** — When server code queries a content collection, it passes the request event as the first argument; the event-less form is for Vue code only (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/**` · Src: [41]
- **[STACK-NO-CONTENT-V2-APIS] No removed Content v2 APIs are used** — Code uses none of the APIs removed in Nuxt Content v3: the v2 query and navigation functions, the v2 document, list, navigation and query components, the `_path` field and the directory-level configuration file (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**`, `content/**` · Src: [43]

## 11. Sentry SDK

- **[STACK-NO-LEGACY-SENTRY-BOOTSTRAP] No legacy monitoring server bootstrap** — No legacy server instrumentation file exists in the public directory and no start command preloads the monitoring server config, because the module bundles it into the server build and it initializes itself (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `package.json`, `Dockerfile`, `sentry.*.config.ts` · Src: [44]
- **[STACK-SENTRY-CONFIG-SPLIT] Monitoring config files and module options are split** — The monitoring server config reads its settings from the process environment, because it initializes before runtime configuration is available, while the client config may read public runtime configuration; runtime SDK options are passed to initialization in those two files, and the module configuration keeps only module and build options (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts` · Src: [45]
- **[STACK-NO-REMOVED-SENTRY-OPTIONS] No removed or no-op monitoring options** — The monitoring SDK initialization and module configuration include no option that the installed major version removed, deprecated or turned into a no-op under span streaming (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**` · Src: [44]

## 12. PWA module

- **[STACK-PWA-ACCESS-UNDEFINED-SAFE] PWA module access tolerates absence** — Every read of the PWA module's injected API guards against its absence, because it is undefined when PWA is disabled and in development unless development mode is enabled, and its features are unavailable when plugin registration is off (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**` · Src: [46], [47]

## 13. Zod

- **[STACK-ZOD-COERCION-TRAPS] Schema coercion traps are avoided** — String inputs carrying booleans (environment variables, query parameters, cookie values) are parsed with a string-boolean parser or an explicit enum, because generic boolean coercion parses "false" as `true`; numeric coercion is never applied to values that may be empty strings without a guard, since an empty string silently coerces to `0` (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `shared/schemas/**`, `server/utils/env/**`, `server/**` · Src: [48]
- **[STACK-ZOD-CATCH-INTENDED-ONLY] Schema fallbacks are intentional only** — A schema fallback, which returns its default on any validation error without surfacing the issue, appears only where a silent default is the intended behavior (for example tolerant preference parsing), never on request-body, query or upstream DTO schemas (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/schemas/**`, `server/**`, `app/**` · Src: [48]
- **[STACK-NO-DEPRECATED-ZOD-APIS] No deprecated Zod 4 APIs** — Code uses no API that Zod 4 deprecated or removed: the string-format method forms, schema merging, the strict and passthrough object methods, native enums, the `message` parameter, the error formatting helpers, manual issue addition and promise schemas (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `shared/**`, `server/**`, `app/**` · Src: [49], [48]

## 14. Stack currency and deprecations

- **[STACK-NO-DEPRECATED-HEAD-MODULE-APIS] No deprecated head and module APIs** — Head and SEO metadata entries use none of the properties removed in the installed Unhead major and pass no Promise as input; module configuration uses no flag or scanning behavior deprecated by the installed version (verified: nuxt 4.6, @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/**/*.vue`, `app/composables/**` · Src: [10]
- **[STACK-CLEAN-BUILD-DIAGNOSTICS] Build and dev start print no deprecation diagnostics** — A production build and a development start print no deprecation warning or diagnostic code from Nuxt, Nuxt modules, Vue or Pinia; each one is resolved or recorded as a decision (verified: nuxt 4.6, pinia 4.1).
  Evidence: `command` · Diff: ✗ · Severity: low · Src: [11], [28]

## 15. Platinum aims

- **[STACK-NO-EXPERIMENTAL-FLAGS] No experimental flag remains enabled** — The framework and module configuration sets no experimental flag, because experimental features can be removed or modified without a deprecation cycle (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `nuxt.config.ts` · Src: [12]

## Sources

[1] Nuxt — useAsyncData — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[2] Nuxt — useRequestFetch — https://nuxt.com/docs/4.x/api/composables/use-request-fetch — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[3] Nuxt — $fetch — https://nuxt.com/docs/4.x/api/utils/dollarfetch — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[4] Nuxt — callOnce — https://nuxt.com/docs/4.x/api/utils/call-once — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[5] Nuxt — useState — https://nuxt.com/docs/4.x/api/composables/use-state — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[6] Nuxt — State Management (best practices) — https://nuxt.com/docs/4.x/getting-started/state-management — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[7] Nuxt — Auto-imports (Vue and Nuxt composables context) — https://nuxt.com/docs/4.x/guide/concepts/auto-imports — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[8] Nuxt — plugins directory — https://nuxt.com/docs/4.x/directory-structure/app/plugins — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[9] Nuxt — Configuration (runtimeConfig vs app.config) — https://nuxt.com/docs/4.x/getting-started/configuration — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[10] Nuxt — Upgrade Guide (Testing Nuxt 5, nuxt/server, Nuxt 4 changes) — https://nuxt.com/docs/4.x/getting-started/upgrade — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[11] Nuxt — B5001 (missing compatibilityDate) — https://nuxt.com/docs/4.x/errors/b5001 — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[12] Nuxt — Experimental Features — https://nuxt.com/docs/4.x/guide/going-further/experimental-features — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[13] Nuxt — TypeScript (type-checking) — https://nuxt.com/docs/4.x/guide/concepts/typescript — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[14] Nuxt — error.vue — https://nuxt.com/docs/4.x/directory-structure/app/error — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[15] Nuxt — NuxtErrorBoundary — https://nuxt.com/docs/4.x/api/components/nuxt-error-boundary — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[16] Nuxt — Rendering Modes (route rules) — https://nuxt.com/docs/4.x/guide/concepts/rendering — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[18] Vue — Server-Side Rendering (SSR) — https://vuejs.org/guide/scaling-up/ssr — fetched 2026-10-31 (vue 3.5)
[19] Vue — Watchers — https://vuejs.org/guide/essentials/watchers — fetched 2026-10-31 (vue 3.5)
[20] Vue — Template Refs — https://vuejs.org/guide/essentials/template-refs — fetched 2026-10-31 (vue 3.5)
[22] Pinia — Defining a Store — https://pinia.vuejs.org/core-concepts/ — fetched 2026-10-31 (pinia 4.1, docs v4 branch)
[23] Pinia — Composing Stores — https://pinia.vuejs.org/cookbook/composing-stores.html — fetched 2026-10-31 (pinia 4.1, docs v4 branch)
[25] Pinia — Dealing with Composables (skipHydrate) — https://pinia.vuejs.org/cookbook/composables.html — fetched 2026-10-31 (pinia 4.1, docs v4 branch)
[26] Pinia — Nuxt (callOnce, auto imports, storesDirs) — https://pinia.vuejs.org/ssr/nuxt.html — fetched 2026-10-31 (pinia 4.1, @pinia/nuxt 1.0)
[27] Pinia — @pinia/nuxt ModuleOptions — https://pinia.vuejs.org/api/%40pinia/nuxt/interfaces/ModuleOptions.html — fetched 2026-10-31 (@pinia/nuxt 1.0)
[28] Pinia — CHANGELOG (4.0.0 breaking changes, 4.1.0) — https://github.com/vuejs/pinia/blob/v4/packages/pinia/CHANGELOG.md — fetched 2026-10-31 (pinia 4.1)
[29] VueUse — useMediaQuery (SSR) — https://vueuse.org/core/useMediaQuery/ — fetched 2026-10-31 (@vueuse/core 15.0)
[30] VueUse — useBreakpoints (ssrWidth) — https://vueuse.org/core/useBreakpoints/ — fetched 2026-10-31 (@vueuse/core 15.0)
[31] VueUse — useStorage (Nuxt auto-import note) — https://vueuse.org/core/useStorage/ — fetched 2026-10-31 (@vueuse/core 15.0)
[32] Nuxt UI — App component — https://ui.nuxt.com/docs/components/app — fetched 2026-10-31 (@nuxt/ui 4.12)
[33] Nuxt UI — Installation, Nuxt (experimental.componentDetection) — https://ui.nuxt.com/docs/getting-started/installation/nuxt — fetched 2026-10-31 (@nuxt/ui 4.12)
[34] @nuxtjs/i18n — Options — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/04.api/00.options.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[35] @nuxtjs/i18n — Vue I18n Configuration (i18n.config.ts per request) — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/01.getting-started/03.vue-i18n.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[36] @nuxtjs/i18n — defineI18nLocale — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/06.composables/11.define-i18n-locale.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[37] h3 — Request utils (readValidatedBody, getValidatedQuery) — https://github.com/h3js/h3/blob/v1.15.11/docs/2.utils/1.request.md — fetched 2026-10-31 (h3 1.15)
[38] h3 — validateData source — https://github.com/h3js/h3/blob/v1.15.11/src/utils/internal/validate.ts — fetched 2026-10-31 (h3 1.15)
[40] Nitro — Cache (varies, JSON serialization) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/1.guide/6.cache.md — fetched 2026-10-31 (nitropack 2.13)
[41] Nuxt Content — queryCollection (server usage) — https://content.nuxt.com/docs/utils/query-collection — fetched 2026-10-31 (@nuxt/content 3.16)
[43] Nuxt Content — Migration from v2 — https://content.nuxt.com/docs/getting-started/migration — fetched 2026-10-31 (@nuxt/content 3.16)
[44] Sentry JavaScript SDK — MIGRATION.md (v10 to v11) — https://github.com/getsentry/sentry-javascript/blob/11.9.0/MIGRATION.md — fetched 2026-10-31 (@sentry/nuxt 11.9)
[45] Sentry — Nuxt manual setup — https://docs.sentry.io/platforms/javascript/guides/nuxt/manual-setup/ — fetched 2026-10-31 (@sentry/nuxt 11.9)
[46] Vite PWA — Nuxt framework guide ($pwa, registerPlugin) — https://github.com/vite-pwa/docs/blob/main/frameworks/nuxt.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1)
[47] Vite PWA — Development (devOptions) — https://github.com/vite-pwa/docs/blob/main/guide/development.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1)
[48] Zod — API (coercion, stringbool, catch) — https://github.com/colinhacks/zod/blob/v4.6.7/packages/docs/content/api.mdx — fetched 2026-10-31 (zod 4.6)
[49] Zod — Migration guide / v4 changelog (deprecations) — https://github.com/colinhacks/zod/blob/v4.6.7/packages/docs/content/v4/changelog.mdx — fetched 2026-10-31 (zod 4.6)
