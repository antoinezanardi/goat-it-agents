# PERF — Performance

Loading, rendering and runtime performance of the Goat It web game across its server-rendered pages: Core Web Vitals budgets and measurement, client JavaScript and CSS cost (route chunks, lazy components and hydration, scoped heavy libraries and the in-browser content database), fonts, images, SSR payload size and Vue reactivity cost, interaction responsiveness and animation, HTTP caching and compression of served assets, back/forward cache eligibility, server response time, memory growth during long game sessions, and web sustainability.

The professional bar is a fast, stable and responsive game on mid-range mobile devices: measured against the documented budgets in the lab and in the field, guarded in CI against regressions, and free of avoidable client cost. Platinum aims (section 12) add field-diagnostics and sustainability targets beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/performance.md` (planned new doc, section `## GOAT audit decisions`: budgets, measured pages, interaction scenarios, sustainability goals).

**Not in this category:** hydration mismatch causes, `$fetch` in `<script setup>`, `useAsyncData` key consistency → STACK · service-worker precache scope and browser support baseline → PWA · reduced motion → A11Y · animation durations, loading states and perceived performance → UX · upstream timeouts and retries → REL · reverse-proxy configuration → PLAT · security headers and CSP → SEC. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Budgets & measurement](#1-budgets--measurement)
- [2. JavaScript cost](#2-javascript-cost)
- [3. CSS & fonts](#3-css--fonts)
- [4. Images](#4-images)
- [5. SSR payload & large data](#5-ssr-payload--large-data)
- [6. INP & animation](#6-inp--animation)
- [7. Caching & delivery](#7-caching--delivery)
- [8. bfcache](#8-bfcache)
- [9. Server performance](#9-server-performance)
- [10. Memory & leaks](#10-memory--leaks)
- [11. Sustainability](#11-sustainability)
- [12. Platinum aims](#12-platinum-aims)
- [Sources](#sources)

## 1. Budgets & measurement

- **[PERF-LAB-WEB-VITALS-SCORE] Lab Core Web Vitals and score** — Mobile Lighthouse runs of every documented measured page meet the documented lab budgets for LCP, CLS and performance score, which are at least as strict as the "good" Core Web Vitals bands (LCP ≤ 2500 ms, CLS ≤ 0.1) and the "good" Lighthouse score band (90–100).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [23], project: docs/performance.md
- **[PERF-FIELD-VITALS-P75] Field Core Web Vitals at p75** — Field data (RUM or CrUX) shows LCP ≤ 2500 ms, INP ≤ 200 ms and CLS ≤ 0.1 at the 75th percentile, reported separately for mobile and desktop; INP verdicts never come from lab runs.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [1]
- **[PERF-RUM-COLLECTION-ONCE] Field RUM collection** — The client registers its Core Web Vitals metric observers (LCP, INP, CLS, TTFB, FCP) exactly once per page load, reports each metric with a delivery method that survives page unload, and tags every report with the navigation type so back/forward restores are analysed apart from full loads.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/plugins/**`, `nuxt.config.ts` · Src: [25]
- **[PERF-LIGHTHOUSE-CI-ASSERTIONS] Lighthouse CI assertions** — CI runs Lighthouse on every documented measured page with assertions on LCP, TBT, CLS and the performance score at the documented budgets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/**`, `.github/actions/**` · Src: [18], [23], project: docs/performance.md
- **[PERF-BUNDLE-BUDGETS-JS-CSS] Bundle budgets cover JS and CSS** — The size-budget configuration sets an explicit byte limit for all client JavaScript and all client CSS in the build output, and a package script runs that configuration.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/size-limit/**`, `package.json` · Src: [18], project: docs/performance.md
- **[PERF-PAGE-TYPE-JS-BUDGET] Per-page-type budget** — The initial JavaScript of each documented page type (entry chunk plus the page chunk and its static imports) has its own ceiling, separate from the aggregate client JavaScript limit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/size-limit/**` · Src: [18], project: docs/performance.md
- **[PERF-BASE-COMMIT-REGRESSION] Regression detected against the base commit** — The bundle-size job measures both the pull-request build and the exact base commit and reports or fails on a size regression, not only on an absolute budget overflow.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/bundle-size/**`, `scripts/bundle-size/**` · Src: [18]
- **[PERF-BUNDLE-BUDGETS-PASS] Bundle budgets pass** — The documented bundle-size command run after a fresh production build reports every size-limit entry under its limit.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [18], project: docs/performance.md

## 2. JavaScript cost

- **[PERF-PER-ROUTE-CHUNKS] Per-route chunks** — The built client output contains a separate chunk per page type, and the entry chunk contains no page-only feature code.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: high · Src: [9], [19]
- **[PERF-ANIMATION-LIB-NOT-INITIAL] Animation library absent from initial graph** — In the built client, the animation library code lives only in a dynamically imported chunk; neither the entry chunk nor the modulepreload set of the home page contains it.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: high · Look: `app/composables/core/useGsap/**` · Src: [9], [21]
- **[PERF-ANIMATION-LIB-SINGLE-LOADER] Animation library loaded through one loader** — No runtime import of the animation library exists outside its single documented loader unit; other files use type-only imports and obtain the instance through that loader.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**` · Src: [9], [21], project: docs/architecture.md §4.5
- **[PERF-SENTRY-CLIENT-SCOPED] Client monitoring SDK is scoped** — The client error-monitoring init imports no replay, browser-tracing or profiling integration unless a documented decision accepts their bundle cost (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.client.config.ts`, `shared/utils/helpers/sentry/**` · Src: [32], project: docs/performance.md
- **[PERF-CONTENT-DB-CONTENT-PAGES] Content client database confined to content pages** — Content collection queries run in server-rendered data fetching on content pages only; no component rendered on the home or game pages queries the content collection, because the first client-side query downloads the full database dump and starts an in-browser WASM database (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**`, `content.config.ts` · Src: [30]
- **[PERF-NO-CONTENT-DUMP-GAME] No content dump on game flows** — Loading the home and game pages and navigating between them triggers no content database dump or `.wasm` download in the network log.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [30]
- **[PERF-NO-GLOBAL-COMPONENTS] No globally registered components** — The framework's global component registration is never enabled and no component is declared global, because each global component is emitted as its own async chunk registered app-wide (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/components/**` · Src: [20]
- **[PERF-OFF-CRITICAL-LAZY] Off-critical-path components lazy** — Components not needed for first render (for example modals, popovers, tutorials) load their code on first use through lazy components, and a server-rendered lazy component below the fold or interactive only on demand uses a hydration strategy (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/composables/ui/useLazyModal/**` · Src: [19], [20], [21]
- **[PERF-NO-DELAYED-HYDRATION-ATF] No delayed hydration above the fold** — Content in the initial viewport hydrates eagerly; no delayed-hydration strategy is set on it (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**` · Src: [20]
- **[PERF-HYDRATION-STRATEGY-USABLE] Hydration strategy usable** — Each lazy component sets at most one hydration strategy, declared statically, is not imported directly from the component alias, never uses never-hydrate on interactive UI, and shares no two-way binding that would force hydration (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/pages/**` · Src: [20]
- **[PERF-PREFETCH-VOLUME-BOUNDED] Prefetch volume bounded** — The SSR HTML of the home page carries prefetch hints only for chunks of likely next navigations; chunks never needed from that page are excluded from prefetching (verified: nuxt 4.6).
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [11], [19]
- **[PERF-NO-DUPLICATE-DEPENDENCIES] No duplicated dependency copies** — Each library appears once in the client chunk graph, in a single version.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [9]
- **[PERF-TREE-SHAKEABLE-ES-MODULES] Tree-shakeable ES module dependencies** — Packages reaching the client bundle ship ES modules and are consumed through named imports; no CommonJS-only package is bundled whole.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [21]
- **[PERF-NO-LEGACY-JAVASCRIPT] No legacy JavaScript** — Client chunks contain no polyfills and no down-levelled syntax for features supported by the documented browser baseline.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [9], project: docs/pwa.md
- **[PERF-THIRD-PARTY-SDK-DEFERRED] Third-party SDKs deferred** — A third-party SDK other than error monitoring (for example analytics, chat, ads) loads after hydration through a deferred trigger and never in the critical head path.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/plugins/**`, `nuxt.config.ts` · Src: [19]
- **[PERF-CLIENT-PLUGINS-CHEAP] Client plugins stay cheap** — Client plugins do no heavy synchronous work during hydration; expensive logic is deferred to lazy code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/plugins/**` · Src: [19]

## 3. CSS & fonts

- **[PERF-RENDER-BLOCKING-CSS-BUDGET] Render-blocking CSS budget** — The render-blocking stylesheet transfer size of the home page is smaller than its LCP resource, or the critical CSS is inlined; route-specific stylesheets are not shipped to routes that do not use them.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [2]
- **[PERF-UI-CSS-USED-COMPONENTS] UI library CSS limited to used components** — The UI library generates CSS only for the components (and their dependencies) the source uses (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [31]
- **[PERF-THEME-COLOR-ALIASES-TRIMMED] Theme colour aliases trimmed** — The configured theme colour aliases are limited to those the app uses, because each alias generates a full set of shades in component themes (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `nuxt.config.ts`, `app/app.config.ts` · Src: [31]
- **[PERF-FONTS-WOFF2-ONLY] WOFF2 only** — Every font-face source and every font file requested by pages is WOFF2; no other font format is requested on page load.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `public/fonts/**` · Src: [6]
- **[PERF-FONTS-LIMITED-SUBSET] Fonts limited and subset** — Pages load one family and the minimum number of files split by unicode-range that covers the script ranges of the supported locales; variable-font axes are restricted to those used.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/**`, `public/fonts/**` · Src: [6], [26]
- **[PERF-FONT-DISPLAY-EXPLICIT] Font display behaviour is explicit** — Every font-face sets `font-display: swap` or `optional`; `block` and `auto` are never used for body text.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**` · Src: [6]
- **[PERF-FONT-FALLBACK-METRICS] Fallback metric overrides** — The fallback font face declares size, ascent, descent and line-gap overrides so the swap to the web font causes no visible layout shift.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/**` · Src: [4], [6]
- **[PERF-NO-ICON-FONTS-RUNTIME-IMPORTS] No icon fonts or runtime stylesheet imports** — Icons render as SVG, never as an icon font, and no stylesheet or font CSS reaches the browser through a runtime CSS import or a remote URL (build-inlined local imports are allowed).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/**`, `nuxt.config.ts` · Src: [6]

## 4. Images

- **[PERF-LCP-IMAGE-NOT-LAZY] LCP image never lazy-loaded** — Every above-the-fold image of the documented measured pages carries no `loading="lazy"`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/pages/**`, `app/components/**` · Src: [2], [10]
- **[PERF-LCP-IMAGE-DISCOVERABLE-PRIORITY] LCP image discoverable with high priority** — The LCP image is an `<img>` whose `src` is in the SSR HTML with `fetchpriority="high"`; it is never injected by client JavaScript or rendered inside a client-only component.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/pages/**` · Src: [2]
- **[PERF-BACKGROUND-LCP-PRELOADED] Background LCP preloaded** — When a CSS `background-image` can be the LCP element, the page emits a matching image preload with high fetch priority.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `public/img/**` · Src: [2], [8]
- **[PERF-IMAGE-DIMENSIONS-RESERVED] Dimensions on every image** — Every `<img>` has `width` and `height` attributes or a CSS `aspect-ratio`, so space is reserved before the image loads.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**` · Src: [4]
- **[PERF-MODERN-IMAGE-FORMATS] Modern image formats** — Images rendered in pages are AVIF or WebP (with a `<picture>` fallback when a legacy format is still required); no image above the documented size limit is served as PNG or JPEG.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `public/img/**`, `app/components/**` · Src: [7], project: docs/performance.md
- **[PERF-IMAGES-CORRECTLY-SIZED] Correctly sized images** — Lighthouse "Properly size images" passes on every documented measured page: intrinsic size matches rendered CSS pixels × DPR (beyond DPR 2 is rarely perceivable).
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [7]
- **[PERF-SRCSET-PAIRED-SIZES] Responsive image widths declare sizes** — When `srcset` uses width descriptors, the same element sets `sizes`, because width descriptors are ignored without it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**` · Src: [7]
- **[PERF-BELOW-FOLD-MEDIA-LAZY] Lazy loading for below-the-fold media** — Images that start below the fold or render inside modals, drawers or popovers use `loading="lazy"`.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**` · Src: [10]

## 5. SSR payload & large data

- **[PERF-NO-DUPLICATE-HYDRATION-REQUESTS] No duplicate requests on hydration** — During hydration of every documented measured page, the network log shows no repeat of a request already resolved during SSR; that data arrives through the payload (verified: nuxt 4.6).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [19], [28]
- **[PERF-PAYLOAD-BOUNDED-PER-ROUTE] Payload bounded per route** — The serialized SSR payload of each route holds only data the page renders (no unused upstream fields or duplicated catalogs), and data not needed after hydration is excluded from it (verified: nuxt 4.6).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [22], [28]
- **[PERF-SHALLOW-REACTIVITY-LARGE-DATA] Shallow reactivity for large immutable data** — Large immutable structures held in refs or stores use shallow reactivity and are updated by replacing the root value (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `app/composables/**` · Src: [21]
- **[PERF-V-MEMO-CORRECT-USE] Memoized list rendering is used correctly** — `v-memo` sits on the same element as `v-for`, is reserved for large lists or measured hotspots, and its dependency array covers every value the subtree renders (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/pages/**` · Src: [21], [29]
- **[PERF-STABLE-PROPS-IN-LISTS] Stable props in lists** — Parents pass per-item primitives instead of a shared changing value to list children, so only affected children re-render (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**` · Src: [21]
- **[PERF-CLIENT-ONLY-OFF-LCP-PATH] Client-only content off the LCP path** — Client-only components never wrap above-the-fold content of the documented measured pages; the LCP-element rule is PERF-LCP-IMAGE-DISCOVERABLE-PRIORITY (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/layouts/**`, `app/App.vue` · Src: [20]
- **[PERF-STATIC-ROUTES-PRERENDERED] Static routes prerendered** — Routes whose HTML is identical for every request and needs no hydration are prerendered without client scripts; cookie-localized interactive routes are not prerendered.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `nuxt.config.ts` · Src: [19], [27], project: docs/pwa.md §3

## 6. INP & animation

- **[PERF-NO-LONG-TASKS-INTERACTIONS] No long tasks on key interactions** — A DevTools Performance recording with the documented CPU throttling shows no main-thread task over 50 ms during load or during each documented key interaction.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [12], project: docs/performance.md
- **[PERF-INTERACTION-LATENCY-200MS] Interaction latency within 200 ms** — In the same recording, each documented key interaction presents its next frame within 200 ms.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [3], [19], project: docs/performance.md
- **[PERF-BULK-WORK-YIELDS] Bulk work yields** — A loop or work queue that can exceed 50 ms yields to the main thread, batching to a 50 ms deadline; no input-pending polling or busy-wait is used.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**`, `app/utils/**` · Src: [12]
- **[PERF-HANDLERS-PAINT-FIRST] Handlers paint first** — Event handlers of primary interactions apply the visual update first and defer non-visual work (for example persistence, telemetry, logging) to a later task.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/composables/**` · Src: [3]
- **[PERF-NO-LAYOUT-THRASHING] No layout thrashing** — No code writes styles and then reads layout in the same task inside loops, scroll or resize handlers, or animation callbacks.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/composables/**`, `app/utils/**` · Src: [3]
- **[PERF-COMPOSITED-ANIMATIONS-ONLY] Composited animations only** — CSS transitions, keyframes and script-driven tweens animate `transform` and `opacity` only, never layout-affecting or paint-heavy properties; `will-change` is set only while an element animates, never as a permanent rule on many elements.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `app/components/**` · Src: [4], [13]
- **[PERF-DOM-SIZE-BOUNDED] DOM size bounded** — Lighthouse DOM size on every documented measured page, in its default state, stays below the documented element budget and never reaches the Lighthouse failing threshold.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [14], project: docs/performance.md
- **[PERF-LARGE-LISTS-VIRTUALIZED] Large lists virtualized** — A rendered list that can exceed the documented item threshold renders only viewport-adjacent items; long sections rendered offscreen use `content-visibility: auto` with an intrinsic-size hint to avoid scrollbar jitter.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**` · Src: [21], project: docs/performance.md

## 7. Caching & delivery

- **[PERF-HASHED-ASSETS-IMMUTABLE] Hashed build assets immutable** — Responses for hashed build assets carry `Cache-Control: public, max-age=31536000, immutable`.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [17]
- **[PERF-IMMUTABLE-VERSIONED-URLS-ONLY] Immutable only for versioned URLs** — Every path served as immutable changes its URL whenever its content changes (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `public/**` · Src: [17], [27]
- **[PERF-DOCUMENTS-REVALIDATE-NO-STORE] Documents revalidate, never no-store** — HTML documents are served `no-cache` or `max-age=0, must-revalidate`; `no-store` stays scoped to API and health-probe responses so pages remain bfcache-eligible.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/utils/security/**` · Src: [16], [17], project: docs/security.md
- **[PERF-PUBLIC-ASSETS-PRECOMPRESSED] Public assets precompressed** — Static public assets are precompressed with gzip and brotli for every compressible type above the minimum size, and never for already-compressed types such as WOFF2 or raster images (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [27]
- **[PERF-COMPRESSED-RESPONSES-SERVED] Compressed responses served** — Production responses for JS, CSS, SVG, SSR HTML and API JSON carry `Content-Encoding: br` (gzip fallback) with `Vary: Accept-Encoding`.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5]
- **[PERF-NO-REDIRECT-HOPS] No redirect hops** — HTTPS navigations to every documented measured page resolve with no same-origin redirect (no trailing-slash or locale bounce).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5]
- **[PERF-MULTIPLEXED-PROTOCOL] Multiplexed protocol** — Production serves documents and assets over HTTP/2 or HTTP/3, as shown by the DevTools protocol column or the `Alt-Svc` header.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5]
- **[PERF-RESOURCE-HINTS-JUSTIFIED] Resource hints justified** — `preconnect` appears only for critical cross-origin origins (with `crossorigin` for CORS fetches such as fonts); other origins get at most `dns-prefetch`.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/App.vue`, `nuxt.config.ts` · Src: [8]
- **[PERF-PRELOADS-WELL-FORMED] Preloads well-formed** — Pages carry no more manual preloads than the documented limit, all consumed with no preloaded-but-not-used warning; every manual preload sets `as`, font preloads add `crossorigin` and `type="font/woff2"`, and responsive image preloads use `imagesrcset`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/pages/**` · Src: [8], project: docs/performance.md

## 8. bfcache

- **[PERF-NO-UNLOAD-LISTENERS] No unload listeners** — No `unload` listener exists in app code or bundled dependencies (Lighthouse `no-unload-listeners` passes).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**` · Src: [16]
- **[PERF-BEFOREUNLOAD-CONDITIONAL] Unload prompts are conditional** — A `beforeunload` listener is attached only while unsaved state exists and removed as soon as it is gone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**`, `app/components/**` · Src: [16]
- **[PERF-RESTORE-REFRESHES-STALE-STATE] Restore refreshes stale state** — Lifecycle work uses `pagehide` and `pageshow`, and a `pageshow` with `event.persisted` refreshes state that can be stale after a restore (for example connectivity status).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**`, `app/plugins/**` · Src: [16]
- **[PERF-BFCACHE-ELIGIBILITY-VERIFIED] bfcache eligibility verified** — DevTools Application → Back/forward cache → "Test back/forward cache" reports a restore for every documented measured page.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [16]

## 9. Server performance

- **[PERF-TTFB-BUDGET-P75] TTFB budget** — Navigation TTFB for every documented measured page is ≤ 0.8 s at p75 (0.8–1.8 s needs improvement, > 1.8 s is poor).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [2], [5]
- **[PERF-SERVER-TIMING-EXPOSED] Server-Timing exposed** — Document responses expose SSR and upstream phases through `Server-Timing`, so server time is measurable even behind caching (verified: nitropack 2.13).
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [5], [27]
- **[PERF-SSR-AWAITS-RENDERED-DATA] SSR awaits only rendered data** — Server rendering awaits only data the initial view renders; data used after an interaction is fetched on demand or lazily (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/stores/**`, `app/composables/**` · Src: [19], [28]
- **[PERF-HTML-CACHE-RESPECTS-VARIANCE] HTML route caching respects variance** — Any cache applied to HTML routes varies on the documented locale selector and never replays a per-request CSP nonce.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [19], [27], project: docs/security.md, project: docs/pwa.md

## 10. Memory & leaks

- **[PERF-NO-DETACHED-DOM-CYCLES] No detached DOM after navigation cycles** — A heap snapshot filtered on Detached is empty after the documented number of open/close and navigation cycles, and a Performance recording with forced GC at start and end shows the JS heap back at baseline after repeated games and question navigation.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [24], project: docs/performance.md
- **[PERF-TEARDOWN-LISTENERS-OBSERVERS-TIMERS] Teardown for listeners, observers and timers** — Every event listener, observer, interval and pending timeout created by a component or composable is released on unmount or scope disposal, or registered through a scope-bound helper.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/composables/**` · Src: [24]
- **[PERF-ANIMATIONS-REVERTED-UNMOUNT] Animations reverted on unmount** — Every tween, timeline or animation context created by a component is killed or reverted on unmount.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**`, `app/composables/**` · Src: [13], [24]
- **[PERF-SERVER-CACHES-BOUNDED] Bounded server caches** — Every in-process server map or cache has a TTL and a size cap; no map grows without bound with request input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/**`, `server/middleware/**` · Src: [5]

## 11. Sustainability

- **[PERF-RESOURCE-GOALS-DEFINED] Resource goals defined** — The decision doc defines measurable limits on transferred bytes, requests and rendered elements per page type, tracked over time; every third-party resource is assessed, self-hosted where possible, loaded only when needed and counted in those budgets.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [18], [26], project: docs/performance.md
- **[PERF-ANIMATION-SERVES-TASK] Animation only where it serves the task** — No decorative loop animation runs continuously; animation is tied to game feedback and pauses when offscreen or when the tab is hidden.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/**`, `app/components/**` · Src: [26]

## 12. Platinum aims

- **[PERF-FIELD-INP-ATTRIBUTION] Field INP attribution collected** — Field reports of slow interactions include attribution data (interaction target, input delay, processing and presentation phases), so every p75 INP regression is traceable to a specific interaction.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `app/plugins/**`, `nuxt.config.ts` · Src: [3], [25]
- **[PERF-PAGE-WEIGHT-TRACKED-TREND] Page weight and footprint tracked over time** — Transferred bytes per page type are recorded on every release and compared with the documented sustainability limits, so the trend is visible and regressions are flagged.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `.github/workflows/**`, `scripts/bundle-size/**` · Src: [18], [26], project: docs/performance.md

## Sources

[1] Web Vitals — https://web.dev/articles/vitals — fetched 2026-10-31 (last updated 2024-10-31)
[2] Optimize Largest Contentful Paint — https://web.dev/articles/optimize-lcp — fetched 2026-10-31 (last updated 2025-03-31)
[3] Optimize Interaction to Next Paint — https://web.dev/articles/optimize-inp — fetched 2026-10-31 (last updated 2025-09-02)
[4] Optimize Cumulative Layout Shift — https://web.dev/articles/optimize-cls — fetched 2026-10-31 (last updated 2025-02-07)
[5] Optimize Time to First Byte — https://web.dev/articles/optimize-ttfb — fetched 2026-10-31 (last updated 2025-11-28)
[6] Best practices for fonts — https://web.dev/articles/font-best-practices — fetched 2026-10-31 (last updated 2022-10-04)
[7] Image performance (Learn Performance) — https://web.dev/learn/performance/image-performance — fetched 2026-10-31 (last updated 2023-11-01)
[8] Assist the browser with resource hints — https://web.dev/learn/performance/resource-hints — fetched 2026-10-31 (last updated 2023-11-01)
[9] Code-split JavaScript — https://web.dev/learn/performance/code-split-javascript — fetched 2026-10-31 (last updated 2023-12-04)
[10] Lazy load images and iframe elements — https://web.dev/learn/performance/lazy-load-images-and-iframe-elements — fetched 2026-10-31 (last updated 2023-11-01)
[11] Prefetching, prerendering, and service worker precaching — https://web.dev/learn/performance/prefetching-prerendering-precaching — fetched 2026-10-31 (last updated 2023-11-01)
[12] Optimize long tasks — https://web.dev/articles/optimize-long-tasks — fetched 2026-10-31 (last updated 2024-12-19)
[13] How to create high-performance CSS animations — https://web.dev/articles/animations-guide — fetched 2026-10-31 (undated article)
[14] How large DOM sizes affect interactivity — https://web.dev/articles/dom-size-and-interactivity — fetched 2026-10-31 (last updated 2023-05-09)
[16] Back/forward cache — https://web.dev/articles/bfcache — fetched 2026-10-31 (last updated 2026-10-16)
[17] Prevent unnecessary network requests with the HTTP Cache — https://web.dev/articles/http-cache — fetched 2026-10-31 (undated article)
[18] Performance budgets 101 — https://web.dev/articles/performance-budgets-101 — fetched 2026-10-31 (last updated 2018-11-05)
[19] Nuxt performance — https://nuxt.com/docs/4.x/guide/best-practices/performance — fetched 2026-10-31 (nuxt 4.6.3)
[20] Nuxt components directory (lazy components, delayed hydration, global components) — https://nuxt.com/docs/4.x/directory-structure/app/components — fetched 2026-10-31 (nuxt 4.6.3)
[21] Vue Performance — https://vuejs.org/guide/best-practices/performance.html — fetched 2026-10-31 (vue 3.5.44)
[22] Vue Server-Side Rendering (SSR) — https://vuejs.org/guide/scaling-up/ssr.html — fetched 2026-10-31 (Vue 3.5+ docs)
[23] Lighthouse performance scoring — https://developer.chrome.com/docs/lighthouse/performance/performance-scoring — fetched 2026-10-31 (weights unchanged since Lighthouse 10; current stable 13.6.0)
[24] Fix memory problems (Chrome DevTools) — https://developer.chrome.com/docs/devtools/memory-problems — fetched 2026-10-31 (last updated 2024-11-06)
[25] web-vitals README — https://github.com/GoogleChrome/web-vitals — fetched 2026-10-31 (v5 line)
[26] Web Sustainability Guidelines (WSG) — https://w3c.github.io/sustainableweb-wsg/ — fetched 2026-10-31 (W3C IG draft 2026)
[27] Nitro configuration (compressPublicAssets, publicAssets maxAge, serveStatic, timing, routeRules) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/3.config/0.index.md — fetched 2026-10-31 (nitropack 2.13.5)
[28] Nuxt useAsyncData (deep, serialize, lazy, pick) — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6.3)
[29] Vue built-in directives (v-once, v-memo) — https://vuejs.org/api/built-in-directives.html — fetched 2026-10-31 (vue 3.5.44)
[30] Nuxt Content database (WASM SQLite in browser) — https://content.nuxt.com/docs/advanced/database — fetched 2026-10-31 (@nuxt/content 3.16.2)
[31] Nuxt UI installation options (componentDetection, theme.colors) — https://ui.nuxt.com/docs/getting-started/installation/nuxt — fetched 2026-10-31 (@nuxt/ui 4.12.0)
[32] Sentry Nuxt tree shaking — https://docs.sentry.io/platforms/javascript/guides/nuxt/configuration/tree-shaking/ — fetched 2026-10-31 (@sentry/nuxt 11.9.0)
