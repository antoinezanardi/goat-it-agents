# STACK — nuxt module

## Nuxt data fetching and SSR

- **[STACK-SSR-DATA-NOT-BARE-FETCH] SSR data is transferred to the client** — Data rendered during SSR is loaded through a framework mechanism that transfers state to the client; no unmanaged request runs in a component setup, a composable body or a plugin, because it would run again during hydration (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1]
- **[STACK-SSR-REQUEST-AWARE-FETCH] Internal SSR calls forward the request context** — Code that calls the app's internal API routes during SSR uses the framework's request-aware fetcher, so request headers such as the cookie and the language preference reach the server route; hop-by-hop headers are stripped by design (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], project: @decision
- **[STACK-SHARED-ASYNC-KEYS-SHARE-OPTIONS] Shared async-data keys share their options** — Async-data calls that use the same explicit key pass identical data-shaping options (handler, transform, cache lookup and default); only execution-timing options differ, and shared-key calls with custom options live in one composable (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4]
- **[STACK-REACTIVE-ASYNC-KEYS] Reactive inputs produce reactive keys** — An async-data key that depends on reactive input (locale, route parameter, filter) is itself reactive, so each input value is stored and refetched separately (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4]
- **[STACK-ASYNC-HANDLERS-DEFINED-VALUE] Async-data handlers return a defined value** — No async-data handler resolves `undefined` or `null`; absence maps to an explicit empty value, because an undefined result lets the request run again on the client (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3]
- **[STACK-SHALLOW-DATA-NOT-MUTATED] Shallow async data is replaced, not mutated** — No code mutates nested properties of async-data `data` and expects reactivity: the value is shallow by default, so code replaces the whole value or opts in to deep reactivity (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4]
- **[STACK-SSR-STATE-USESTATE] SSR-shared state uses the framework state API** — Cross-component state that must survive SSR and hydration uses the framework's SSR-safe shared state with a key from the documented state-name set and holds only JSON-serializable values (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [6], project: @decision
- **[STACK-COMPOSABLES-VALID-CONTEXT] Composables run in a valid context** — Nuxt and Vue composables are called synchronously inside setup, a Nuxt plugin or route middleware; they never run at module scope or after an `await` outside those contexts, where the Nuxt instance is unavailable (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7]
- **[STACK-PLUGIN-LOADING-DECLARED] Plugin loading strategy is declared** — Nuxt app plugins load sequentially by default; an async plugin that no later plugin depends on is declared parallel, every plugin dependency is declared explicitly, plugin declarations are static, and browser-only plugins are marked client-only (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8]

## Nuxt configuration

- **[STACK-COMPATIBILITY-DATE-DELIBERATE] Compatibility date is set and reviewed** — The framework configuration sets a compatibility date in `YYYY-MM-DD` form, and a change to that date comes with a review of the server and module behaviour defaults it opts into (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9]
- **[STACK-COMPATIBILITY-VERSION-PINNED] Compatibility version stays on the documented major** — The framework compatibility version equals the documented compatibility version; the next-major testing switch, which flips framework defaults, is enabled only by a dedicated migration recorded as a documented decision (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[STACK-EXPERIMENTAL-FLAGS-JUSTIFIED] Experimental flags exist and are justified** — Every experimental flag set in the framework or module configuration exists in the installed version and has a recorded reason and removal trigger in the owning doc (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [10]
- **[STACK-RUNTIME-CONFIG-ACCESS] Runtime code reads deployment settings through runtime config** — App and server runtime code reads deployment settings through the framework's runtime configuration, never directly from the process environment; the app config holds only non-environment, build-time values and reads no process environment, and build-time reads in the framework configuration and documented monitoring-config exceptions are exempt (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], project: @decision

## Errors and route rules

- **[STACK-ERROR-PAGE-CONTRACT] Error page follows the framework contract** — When an app-level error page exists, it sits where the framework requires it, receives the framework error object as its single prop, does not use page metadata, and renders the current error status fields rather than the legacy ones (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12]
- **[STACK-ERROR-CUSTOM-FIELDS-IN-DATA] App errors carry custom fields in data** — App-side error creation and display pass the standard status fields and put any custom field under the error's `data` payload, because other custom fields are dropped (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [12]
- **[STACK-ERROR-BOUNDARY-CLIENT-ONLY] Error boundary is treated as client-only** — When an error boundary component is used, it contains only client-side errors of its default slot; SSR and data errors are handled through async-data error state or the error page (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [13]
- **[STACK-ROUTE-RULES-SWR-TTL-LAYOUTS] SWR route rules carry a TTL and layouts exist** — No route rule enables stale-while-revalidate caching without a max-age: every SWR-cached route sets a TTL in seconds, and every route-rule layout value is `false` or the name of a registered layout (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14]

## Vue reactivity and SSR

- **[STACK-NO-MODULE-SCOPE-STATE] No module-scope reactive state on the server** — No reactive state or mutable collection is created at module scope in code that runs on the server, because module singletons persist across requests and leak one visitor's state into another; state lives in SSR-safe shared state, the store layer or per-call scope (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [15], [6]
- **[STACK-BROWSER-APIS-CLIENT-ONLY] Browser APIs and client effects run only on the client** — Browser globals are reached only in client-only hooks, client-only plugins or behind a client guard, never at module scope or in the synchronous setup body; timers, subscriptions and global listeners are likewise created client-side, because unmount hooks never run during SSR (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [15]
- **[STACK-DETERMINISTIC-SERVER-RENDER] Server render is deterministic** — Rendered output never depends on values that differ between server and client (random values, current time, timezone-dependent formatting, viewport size); such parts render after mount, client-only or from a seed shared through the payload, templates never produce markup the HTML parser rewrites, and exercising each public page in each locale and the documented critical flow in development logs no hydration mismatch warning (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [15], project: @decision
- **[STACK-WATCHERS-SYNCHRONOUS] Watchers are created synchronously** — Watchers are created synchronously during setup; a watcher created in an async callback or after an `await` is not bound to its owner and is stopped manually through its returned handle (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [16]
- **[STACK-TEMPLATE-REF-ARRAYS-UNORDERED] Template-ref arrays are not assumed ordered** — Code reading the element array a template ref produces inside a loop does not rely on it matching the source array order; it maps elements by key or data attribute (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [17]

## Nitro and h3

- **[STACK-VALIDATED-READS-THROWING] Validated reads throw on invalid input** — Validated request-body and query reads receive a validator that throws on invalid input, never a bare schema object or a non-throwing parse result, because h3 v1 fails validation only on a thrown error or `false`; every such read is awaited (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [18], [19]
- **[STACK-CACHED-OUTPUT-VARIES] Cached server output varies on its inputs** — When a cached route or function serves request-dependent output (for example the locale cookie or language preference), its cache declares the request headers it varies on, because all other request headers are dropped when handling cached responses (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [20]
- **[STACK-NUXT-SERVER-IMPORTS-CONSISTENT] Server imports do not mix sources** — When a server file imports helpers from the Nuxt server entry (Nuxt 4.6+), its event handler definition comes from the same entry, because mixing it with the h3 auto-import fails at runtime (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4]

## Stack currency and deprecations

- **[STACK-NO-DEPRECATED-HEAD-MODULE-APIS] No deprecated head and module APIs** — Head and SEO metadata entries use none of the properties removed in the installed Unhead major and pass no Promise as input; module configuration uses no flag or scanning behaviour deprecated by the installed version (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4]

## Sources

[1] Nuxt — $fetch — https://nuxt.com/docs/4.x/api/utils/dollarfetch — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[2] Nuxt — useRequestFetch — https://nuxt.com/docs/4.x/api/composables/use-request-fetch — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[3] Nuxt — useAsyncData — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[4] Nuxt — Upgrade Guide (Testing Nuxt 5, nuxt/server, Nuxt 4 changes) — https://nuxt.com/docs/4.x/getting-started/upgrade — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[5] Nuxt — useState — https://nuxt.com/docs/4.x/api/composables/use-state — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[6] Nuxt — State Management (best practices) — https://nuxt.com/docs/4.x/getting-started/state-management — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[7] Nuxt — Auto-imports (Vue and Nuxt composables context) — https://nuxt.com/docs/4.x/guide/concepts/auto-imports — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[8] Nuxt — plugins directory — https://nuxt.com/docs/4.x/directory-structure/app/plugins — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[9] Nuxt — B5001 (missing compatibilityDate) — https://nuxt.com/docs/4.x/errors/b5001 — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[10] Nuxt — Experimental Features — https://nuxt.com/docs/4.x/guide/going-further/experimental-features — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[11] Nuxt — Configuration (runtimeConfig vs app.config) — https://nuxt.com/docs/4.x/getting-started/configuration — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[12] Nuxt — error.vue — https://nuxt.com/docs/4.x/directory-structure/app/error — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[13] Nuxt — NuxtErrorBoundary — https://nuxt.com/docs/4.x/api/components/nuxt-error-boundary — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[14] Nuxt — Rendering Modes (route rules) — https://nuxt.com/docs/4.x/guide/concepts/rendering — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[15] Vue — Server-Side Rendering (SSR) — https://vuejs.org/guide/scaling-up/ssr — fetched 2026-10-31 (vue 3.5)
[16] Vue — Watchers — https://vuejs.org/guide/essentials/watchers — fetched 2026-10-31 (vue 3.5)
[17] Vue — Template Refs — https://vuejs.org/guide/essentials/template-refs — fetched 2026-10-31 (vue 3.5)
[18] h3 — Request utils (readValidatedBody, getValidatedQuery) — https://github.com/h3js/h3/blob/v1.15.11/docs/2.utils/1.request.md — fetched 2026-10-31 (h3 1.15)
[19] h3 — validateData source — https://github.com/h3js/h3/blob/v1.15.11/src/utils/internal/validate.ts — fetched 2026-10-31 (h3 1.15)
[20] Nitro — Cache (varies, JSON serialization) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/1.guide/6.cache.md — fetched 2026-10-31 (nitropack 2.13)
