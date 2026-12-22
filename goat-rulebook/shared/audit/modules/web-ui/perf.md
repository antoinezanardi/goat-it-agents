# PERF — web-ui module

## Budgets & measurement

- **[PERF-LAB-WEB-VITALS-SCORE] Lab Core Web Vitals and score** — Mobile Lighthouse runs of every documented measured page meet the documented lab budgets for LCP, CLS and performance score, which are at least as strict as the "good" Core Web Vitals bands (LCP ≤ 2500 ms, CLS ≤ 0.1) and the "good" Lighthouse score band (90–100).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[PERF-FIELD-VITALS-P75] Field Core Web Vitals at p75** — Field data (RUM or CrUX) shows LCP ≤ 2500 ms, INP ≤ 200 ms and CLS ≤ 0.1 at the 75th percentile, reported separately for mobile and desktop; INP verdicts never come from lab runs.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [1]
- **[PERF-RUM-COLLECTION-ONCE] Field RUM collection** — The client registers its Core Web Vitals metric observers (LCP, INP, CLS, TTFB, FCP) exactly once per page load, reports each metric with a delivery method that survives page unload, and tags every report with the navigation type so back/forward restores are analysed apart from full loads.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3]
- **[PERF-LIGHTHOUSE-CI-ASSERTIONS] Lighthouse CI assertions** — CI runs Lighthouse on every documented measured page with assertions on LCP, TBT, CLS and the performance score at the documented budgets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [2], project: @decision
- **[PERF-BUNDLE-BUDGETS-JS-CSS] Bundle budgets cover JS and CSS** — The size-budget configuration sets an explicit byte limit for all client JavaScript and all client CSS in the build output, and a package script runs that configuration.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[PERF-PAGE-TYPE-JS-BUDGET] Per-page-type budget** — The initial JavaScript of each documented page type (entry chunk plus the page chunk and its static imports) has its own ceiling, separate from the aggregate client JavaScript limit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[PERF-BASE-COMMIT-REGRESSION] Regression detected against the base commit** — The bundle-size job measures both the pull-request build and the exact base commit and reports or fails on a size regression, not only on an absolute budget overflow.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4]
- **[PERF-BUNDLE-BUDGETS-PASS] Bundle budgets pass** — The documented bundle-size command run after a fresh production build reports every size-limit entry under its limit.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [4], project: @decision
- **[PERF-PAGE-WEIGHT-TRACKED-TREND] Page weight and footprint tracked over time** — Transferred bytes per page type are recorded on every release and compared with the documented sustainability limits, so the trend is visible and regressions are flagged.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], [5], project: @decision

## JavaScript cost

- **[PERF-PER-ROUTE-CHUNKS] Per-route chunks** — The built client output contains a separate chunk per page type, and the entry chunk contains no page-only feature code.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: high · Src: [6], [7]
- **[PERF-NO-DUPLICATE-DEPENDENCIES] No duplicated dependency copies** — Each library appears once in the client chunk graph, in a single version.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [6]
- **[PERF-TREE-SHAKEABLE-ES-MODULES] Tree-shakeable ES module dependencies** — Packages reaching the client bundle ship ES modules and are consumed through named imports; no CommonJS-only package is bundled whole.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [8]
- **[PERF-NO-LEGACY-JAVASCRIPT] No legacy JavaScript** — Client chunks contain no polyfills and no down-levelled syntax for features supported by the documented browser baseline.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [6], project: @decision
- **[PERF-THIRD-PARTY-SDK-DEFERRED] Third-party SDKs deferred** — A third-party SDK other than error monitoring (for example analytics, chat, ads) loads after hydration through a deferred trigger and never in the critical head path.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7]

## CSS & fonts

- **[PERF-RENDER-BLOCKING-CSS-BUDGET] Render-blocking CSS budget** — The render-blocking stylesheet transfer size of every documented measured page is smaller than its LCP resource, or the critical CSS is inlined; route-specific stylesheets are not shipped to routes that do not use them.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [9], project: @decision
- **[PERF-FONTS-WOFF2-ONLY] WOFF2 only** — Every font-face source and every font file requested by pages is WOFF2; no other font format is requested on page load.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [10]
- **[PERF-FONTS-LIMITED-SUBSET] Fonts limited and subset** — Pages load one family and the minimum number of files split by unicode-range that covers the script ranges of the supported locales; variable-font axes are restricted to those used.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [10], [5]
- **[PERF-FONT-DISPLAY-EXPLICIT] Font display behaviour is explicit** — Every font-face sets `font-display: swap` or `optional`; `block` and `auto` are never used for body text.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [10]
- **[PERF-FONT-FALLBACK-METRICS] Fallback metric overrides** — The fallback font face declares size, ascent, descent and line-gap overrides so the swap to the web font causes no visible layout shift.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [11], [10]
- **[PERF-NO-ICON-FONTS-RUNTIME-IMPORTS] No icon fonts or runtime stylesheet imports** — Icons render as SVG, never as an icon font, and no stylesheet or font CSS reaches the browser through a runtime CSS import or a remote URL (build-inlined local imports are allowed).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [10]

## Images

- **[PERF-LCP-IMAGE-NOT-LAZY] LCP image never lazy-loaded** — Every above-the-fold image of the documented measured pages carries no `loading="lazy"`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9], [12], project: @decision
- **[PERF-LCP-IMAGE-DISCOVERABLE-PRIORITY] LCP image discoverable with high priority** — The LCP image is an `<img>` whose `src` is in the initial HTML with `fetchpriority="high"`, or a CSS background image with a matching high-priority preload; it is never injected by client JavaScript or rendered only on the client.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [9]
- **[PERF-BACKGROUND-LCP-PRELOADED] Background LCP preloaded** — When a CSS `background-image` can be the LCP element, the page emits a matching image preload with high fetch priority.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [13]
- **[PERF-IMAGE-DIMENSIONS-RESERVED] Dimensions on every image** — Every `<img>` has `width` and `height` attributes or a CSS `aspect-ratio`, so space is reserved before the image loads.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11]
- **[PERF-MODERN-IMAGE-FORMATS] Modern image formats** — Images rendered in pages are AVIF or WebP (with a `<picture>` fallback when a legacy format is still required); no image above the documented size limit is served as PNG or JPEG.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], project: @decision
- **[PERF-IMAGES-CORRECTLY-SIZED] Correctly sized images** — Lighthouse "Properly size images" passes on every documented measured page: intrinsic size matches rendered CSS pixels × DPR (beyond DPR 2 is rarely perceivable).
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [14], project: @decision
- **[PERF-SRCSET-PAIRED-SIZES] Responsive image widths declare sizes** — When `srcset` uses width descriptors, the same element sets `sizes`, because width descriptors are ignored without it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14]
- **[PERF-BELOW-FOLD-MEDIA-LAZY] Lazy loading for below-the-fold media** — Images that start below the fold or render inside modals, drawers or popovers use `loading="lazy"`.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [12]

## INP & animation

- **[PERF-NO-LONG-TASKS-INTERACTIONS] No long tasks on key interactions** — A DevTools Performance recording with the documented CPU throttling shows no main-thread task over 50 ms during load or during each documented key interaction.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [15], project: @decision
- **[PERF-INTERACTION-LATENCY-200MS] Interaction latency within 200 ms** — In the same recording, each documented key interaction presents its next frame within 200 ms.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [16], [7], project: @decision
- **[PERF-BULK-WORK-YIELDS] Bulk work yields** — A loop or work queue that can exceed 50 ms yields to the main thread, batching to a 50 ms deadline; no input-pending polling or busy-wait is used.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [15]
- **[PERF-HANDLERS-PAINT-FIRST] Handlers paint first** — Event handlers of primary interactions apply the visual update first and defer non-visual work (for example persistence, telemetry, logging) to a later task.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [16]
- **[PERF-NO-LAYOUT-THRASHING] No layout thrashing** — No code writes styles and then reads layout in the same task inside loops, scroll or resize handlers, or animation callbacks.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [16]
- **[PERF-COMPOSITED-ANIMATIONS-ONLY] Composited animations only** — CSS transitions, keyframes and script-driven tweens animate `transform` and `opacity` only, never layout-affecting or paint-heavy properties; `will-change` is set only while an element animates, never as a permanent rule on many elements.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], [17]
- **[PERF-DOM-SIZE-BOUNDED] DOM size bounded** — Lighthouse DOM size on every documented measured page, in its default state, stays below the documented element budget and never reaches the Lighthouse failing threshold.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [18], project: @decision
- **[PERF-LARGE-LISTS-VIRTUALIZED] Large lists virtualized** — A rendered list that can exceed the documented item threshold renders only viewport-adjacent items; long sections rendered offscreen use `content-visibility: auto` with an intrinsic-size hint to avoid scrollbar jitter.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8], project: @decision
- **[PERF-FIELD-INP-ATTRIBUTION] Field INP attribution collected** — Field reports of slow interactions include attribution data (interaction target, input delay, processing and presentation phases), so every p75 INP regression is traceable to a specific interaction.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [16], [3]

## Caching & delivery

- **[PERF-HASHED-ASSETS-IMMUTABLE] Hashed build assets immutable** — Responses for hashed build assets carry `Cache-Control: public, max-age=31536000, immutable`.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [19]
- **[PERF-DOCUMENTS-REVALIDATE-NO-STORE] Documents revalidate, never no-store** — HTML documents are served `no-cache` or `max-age=0, must-revalidate`; `no-store` stays scoped to API and health-probe responses so pages remain bfcache-eligible.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [20], [19], project: @decision
- **[PERF-NO-REDIRECT-HOPS] No redirect hops** — HTTPS navigations to every documented measured page resolve with no same-origin redirect (no trailing-slash or locale bounce).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [21], project: @decision
- **[PERF-RESOURCE-HINTS-JUSTIFIED] Resource hints justified** — `preconnect` appears only for critical cross-origin origins (with `crossorigin` for CORS fetches such as fonts); other origins get at most `dns-prefetch`.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [13]
- **[PERF-PRELOADS-WELL-FORMED] Preloads well-formed** — Pages carry no more manual preloads than the documented limit, all consumed with no preloaded-but-not-used warning; every manual preload sets `as`, font preloads add `crossorigin` and `type="font/woff2"`, and responsive image preloads use `imagesrcset`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [13], project: @decision

## bfcache

- **[PERF-NO-UNLOAD-LISTENERS] No unload listeners** — No `unload` listener exists in app code or bundled dependencies (Lighthouse `no-unload-listeners` passes).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [20]
- **[PERF-BEFOREUNLOAD-CONDITIONAL] Unload prompts are conditional** — A `beforeunload` listener is attached only while unsaved state exists and removed as soon as it is gone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [20]
- **[PERF-RESTORE-REFRESHES-STALE-STATE] Restore refreshes stale state** — Lifecycle work uses `pagehide` and `pageshow`, and a `pageshow` with `event.persisted` refreshes state that can be stale after a restore (for example connectivity status).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [20]
- **[PERF-BFCACHE-ELIGIBILITY-VERIFIED] bfcache eligibility verified** — DevTools Application → Back/forward cache → "Test back/forward cache" reports a restore for every documented measured page.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [20], project: @decision

## Memory & leaks

- **[PERF-NO-DETACHED-DOM-CYCLES] No detached DOM after navigation cycles** — A heap snapshot filtered on Detached is empty after the documented number of open/close and navigation cycles, and a Performance recording with forced GC at start and end shows the JS heap back at baseline after repeated core journeys and navigations.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [22], project: @decision
- **[PERF-TEARDOWN-LISTENERS-OBSERVERS-TIMERS] Teardown for listeners, observers and timers** — Every event listener, observer, interval and pending timeout created by a component or composable is released on unmount or scope disposal, or registered through a scope-bound helper.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [22]
- **[PERF-ANIMATIONS-REVERTED-UNMOUNT] Animations reverted on unmount** — Every tween, timeline or animation context created by a component is killed or reverted on unmount.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [17], [22]

## Sustainability

- **[PERF-RESOURCE-GOALS-DEFINED] Resource goals defined** — The decision doc defines measurable limits on transferred bytes, requests and rendered elements per page type, tracked over time; every third-party resource is assessed, self-hosted where possible, loaded only when needed and counted in those budgets.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], [5], project: @decision
- **[PERF-ANIMATION-SERVES-TASK] Animation only where it serves the task** — No decorative loop animation runs continuously; animation is tied to user feedback and pauses when offscreen or when the tab is hidden.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [5]

## Sources

[1] Web Vitals — https://web.dev/articles/vitals — fetched 2026-10-31 (last updated 2024-10-31)
[2] Lighthouse performance scoring — https://developer.chrome.com/docs/lighthouse/performance/performance-scoring — fetched 2026-10-31 (weights unchanged since Lighthouse 10; current stable 13.6.0)
[3] web-vitals README — https://github.com/GoogleChrome/web-vitals — fetched 2026-10-31 (v5 line)
[4] Performance budgets 101 — https://web.dev/articles/performance-budgets-101 — fetched 2026-10-31 (last updated 2018-11-05)
[5] Web Sustainability Guidelines (WSG) — https://w3c.github.io/sustainableweb-wsg/ — fetched 2026-10-31 (W3C IG draft 2026)
[6] Code-split JavaScript — https://web.dev/learn/performance/code-split-javascript — fetched 2026-10-31 (last updated 2023-12-04)
[7] Nuxt performance — https://nuxt.com/docs/4.x/guide/best-practices/performance — fetched 2026-10-31 (nuxt 4.6.3)
[8] Vue Performance — https://vuejs.org/guide/best-practices/performance.html — fetched 2026-10-31 (vue 3.5.44)
[9] Optimize Largest Contentful Paint — https://web.dev/articles/optimize-lcp — fetched 2026-10-31 (last updated 2025-03-31)
[10] Best practices for fonts — https://web.dev/articles/font-best-practices — fetched 2026-10-31 (last updated 2022-10-04)
[11] Optimize Cumulative Layout Shift — https://web.dev/articles/optimize-cls — fetched 2026-10-31 (last updated 2025-02-07)
[12] Lazy load images and iframe elements — https://web.dev/learn/performance/lazy-load-images-and-iframe-elements — fetched 2026-10-31 (last updated 2023-11-01)
[13] Assist the browser with resource hints — https://web.dev/learn/performance/resource-hints — fetched 2026-10-31 (last updated 2023-11-01)
[14] Image performance (Learn Performance) — https://web.dev/learn/performance/image-performance — fetched 2026-10-31 (last updated 2023-11-01)
[15] Optimize long tasks — https://web.dev/articles/optimize-long-tasks — fetched 2026-10-31 (last updated 2024-12-19)
[16] Optimize Interaction to Next Paint — https://web.dev/articles/optimize-inp — fetched 2026-10-31 (last updated 2025-09-02)
[17] How to create high-performance CSS animations — https://web.dev/articles/animations-guide — fetched 2026-10-31 (undated article)
[18] How large DOM sizes affect interactivity — https://web.dev/articles/dom-size-and-interactivity — fetched 2026-10-31 (last updated 2023-05-09)
[19] Prevent unnecessary network requests with the HTTP Cache — https://web.dev/articles/http-cache — fetched 2026-10-31 (undated article)
[20] Back/forward cache — https://web.dev/articles/bfcache — fetched 2026-10-31 (last updated 2026-10-16)
[21] Optimize Time to First Byte — https://web.dev/articles/optimize-ttfb — fetched 2026-10-31 (last updated 2025-11-28)
[22] Fix memory problems (Chrome DevTools) — https://developer.chrome.com/docs/devtools/memory-problems — fetched 2026-10-31 (last updated 2024-11-06)
