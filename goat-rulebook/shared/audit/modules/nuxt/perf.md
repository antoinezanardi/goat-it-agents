# PERF — nuxt module

## JavaScript cost

- **[PERF-NO-GLOBAL-COMPONENTS] No globally registered components** — The framework's global component registration is never enabled and no component is declared global, because each global component is emitted as its own async chunk registered app-wide (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[PERF-OFF-CRITICAL-LAZY] Off-critical-path components lazy** — Components not needed for first render (for example modals, popovers, tutorials) load their code on first use through lazy components, and a server-rendered lazy component below the fold or interactive only on demand uses a hydration strategy (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [1], [3]
- **[PERF-NO-DELAYED-HYDRATION-ATF] No delayed hydration above the fold** — Content in the initial viewport hydrates eagerly; no delayed-hydration strategy is set on it (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[PERF-HYDRATION-STRATEGY-USABLE] Hydration strategy usable** — Each lazy component sets at most one hydration strategy, declared statically, is not imported directly from the component alias, never uses never-hydrate on interactive UI, and shares no two-way binding that would force hydration (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[PERF-CLIENT-PLUGINS-CHEAP] Client plugins stay cheap** — Client plugins do no heavy synchronous work during hydration; expensive logic is deferred to lazy code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2]
- **[PERF-PREFETCH-VOLUME-BOUNDED] Prefetch volume bounded** — The SSR HTML of each documented entry page carries prefetch hints only for chunks of likely next navigations; chunks never needed from that page are excluded from prefetching (verified: nuxt 4.6).
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [4], [2], project: @decision

## SSR payload & large data

- **[PERF-NO-DUPLICATE-HYDRATION-REQUESTS] No duplicate requests on hydration** — During hydration of every documented measured page, the network log shows no repeat of a request already resolved during SSR; that data arrives through the payload (verified: nuxt 4.6).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [2], [5], project: @decision
- **[PERF-PAYLOAD-BOUNDED-PER-ROUTE] Payload bounded per route** — The serialized SSR payload of each route holds only data the page renders (no unused upstream fields or duplicated catalogs), and data not needed after hydration is excluded from it (verified: nuxt 4.6).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [5]
- **[PERF-SHALLOW-REACTIVITY-LARGE-DATA] Shallow reactivity for large immutable data** — Large immutable structures held in refs or stores use shallow reactivity and are updated by replacing the root value (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3]
- **[PERF-V-MEMO-CORRECT-USE] Memoized list rendering is used correctly** — `v-memo` sits on the same element as `v-for`, is reserved for large lists or measured hotspots, and its dependency array covers every value the subtree renders (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [7]
- **[PERF-STABLE-PROPS-IN-LISTS] Stable props in lists** — Parents pass per-item primitives instead of a shared changing value to list children, so only affected children re-render (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [3]
- **[PERF-CLIENT-ONLY-OFF-LCP-PATH] Client-only content off the LCP path** — Client-only components never wrap above-the-fold content of the documented measured pages; the LCP-element rule is PERF-LCP-IMAGE-DISCOVERABLE-PRIORITY (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision
- **[PERF-STATIC-ROUTES-PRERENDERED] Static routes prerendered** — Routes whose HTML is identical for every request and needs no hydration are prerendered without client scripts; interactive routes whose HTML varies per request are not prerendered.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [2], [8], project: @decision

## Caching & delivery

- **[PERF-PUBLIC-ASSETS-PRECOMPRESSED] Public assets precompressed** — Static public assets are precompressed with gzip and brotli for every compressible type above the minimum size, and never for already-compressed types such as WOFF2 or raster images (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8]

## Server performance

- **[PERF-SERVER-TIMING-EXPOSED] Server-Timing exposed** — Document responses expose SSR and upstream phases through `Server-Timing`, so server time is measurable even behind caching (verified: nitropack 2.13).
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [9], [8]
- **[PERF-SSR-AWAITS-RENDERED-DATA] SSR awaits only rendered data** — Server rendering awaits only data the initial view renders; data used after an interaction is fetched on demand or lazily (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [5]
- **[PERF-HTML-CACHE-RESPECTS-VARIANCE] HTML route caching respects variance** — Any cache applied to HTML routes varies on every documented request-dependent selector (for example the locale) and never replays a per-request CSP nonce.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [8], project: @decision

## Sources

[1] Nuxt components directory (lazy components, delayed hydration, global components) — https://nuxt.com/docs/4.x/directory-structure/app/components — fetched 2026-10-31 (nuxt 4.6.3)
[2] Nuxt performance — https://nuxt.com/docs/4.x/guide/best-practices/performance — fetched 2026-10-31 (nuxt 4.6.3)
[3] Vue Performance — https://vuejs.org/guide/best-practices/performance.html — fetched 2026-10-31 (vue 3.5.44)
[4] Prefetching, prerendering, and service worker precaching — https://web.dev/learn/performance/prefetching-prerendering-precaching — fetched 2026-10-31 (last updated 2023-11-01)
[5] Nuxt useAsyncData (deep, serialize, lazy, pick) — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6.3)
[6] Vue Server-Side Rendering (SSR) — https://vuejs.org/guide/scaling-up/ssr.html — fetched 2026-10-31 (Vue 3.5+ docs)
[7] Vue built-in directives (v-once, v-memo) — https://vuejs.org/api/built-in-directives.html — fetched 2026-10-31 (vue 3.5.44)
[8] Nitro configuration (compressPublicAssets, publicAssets maxAge, serveStatic, timing, routeRules) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/3.config/0.index.md — fetched 2026-10-31 (nitropack 2.13.5)
[9] Optimize Time to First Byte — https://web.dev/articles/optimize-ttfb — fetched 2026-10-31 (last updated 2025-11-28)
