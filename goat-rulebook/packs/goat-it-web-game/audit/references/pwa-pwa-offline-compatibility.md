# PWA — PWA, offline & browser compatibility

Installability, offline behaviour and cross-browser reach of the Goat It web game: the build-time web manifest, the generated service worker and its update strategy, the offline-shell precache, runtime caching scope (including the rule that no API response is cached) and Cache Storage contents, the prerendered script-free offline fallback and the connectivity UI, iOS/Safari standalone specifics, PWA-specific tests, the browser support policy, manual compatibility verification, progressive enhancement (no-JS, blocked storage) and platform preferences (`color-scheme`, `theme-color`). The bar is a game that installs cleanly, updates without destroying a running session, degrades gracefully offline and runs on every browser in its documented support matrix.

Platinum aims in the final section go beyond conformance: richer install presentation and an automated guard on install-critical identity. Offline gameplay beyond the documented limits is a product decision owned by the decision doc, not an aim.

**Decision doc:** `docs/pwa.md` (section `## GOAT audit decisions`). **Not in this category:** CSP directives (`worker-src`, `img-src`, `manifest-src`) and security headers → SEC · module API guards and hydration mismatch causes → STACK · automated cross-engine browser matrix in the acceptance suite → TEST · reduced motion, forced colors, `prefers-contrast` → A11Y · HTTP caching of hashed build assets and bundle size → PERF · hover-only affordances, touch targets, error-message UX → UX · offline copy parity across locales → I18N · sitemap and indexing rules → SEO · storage consent → PRIV. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Manifest](#1-manifest)
- [2. Service-worker updates](#2-service-worker-updates)
- [3. Precache scope](#3-precache-scope)
- [4. Runtime caching](#4-runtime-caching)
- [5. Offline UX](#5-offline-ux)
- [6. Service-worker security](#6-service-worker-security)
- [7. iOS / Safari](#7-ios--safari)
- [8. PWA testing](#8-pwa-testing)
- [9. Browser support policy](#9-browser-support-policy)
- [10. Compatibility verification](#10-compatibility-verification)
- [11. Progressive enhancement](#11-progressive-enhancement)
- [12. Platform preferences](#12-platform-preferences)
- [13. Platinum aims](#13-platinum-aims)
- [Sources](#sources)

## 1. Manifest

- **[PWA-INSTALLABILITY-MEMBERS-PRESENT] Installability members present** — The built web manifest contains every member required for installability: a name, 192x192 and 512x512 icons, a start URL, an installable display mode, and no `prefer_related_applications: true`.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [1], [2], [19]
- **[PWA-MANIFEST-LINK-SERVER-RENDERED] Manifest link is server-rendered** — Every layout's server-rendered head emits the manifest link, never through client-only code (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/App.vue`, `app/layouts/**` · Src: [16], [2]
- **[PWA-MANIFEST-MIME-TYPE-CORRECT] Manifest is served with the manifest MIME type** — `GET` of the manifest URL on the production server responds 200 with `Content-Type: application/manifest+json`, never `text/html` or `application/octet-stream` (verified: @vite-pwa/nuxt 1.1).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [19], [3]
- **[PWA-MANIFEST-ID-STABLE-CONSTANT] Manifest id is a stable constant** — The manifest `id` is a root-relative constant of the same origin as `start_url`, free of locale, hash or version, and any change to it or to `start_url` is handled as a breaking install change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/**` · Src: [4], [54]
- **[PWA-START-URL-CLEAN-IN-SCOPE] Start URL is clean and inside scope** — `start_url` is a same-origin path inside `scope` that resolves to the game entry and carries no user identifier, session token, locale or tracking query parameter.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `shared/utils/helpers/pwa/**` · Src: [8]
- **[PWA-SCOPE-EXPLICIT-TRAILING-SLASH] Scope is explicit and slash-terminated** — `scope` is set explicitly, starts and ends with `/`, and both `start_url` and every shortcut URL lie inside it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/**` · Src: [9]
- **[PWA-ICON-PURPOSES-SEPARATED] Any and maskable icons are separate files** — The manifest declares plain (`any`) PNG icons at 192x192 and 512x512 plus a separate `maskable` icon file; no entry uses the combined `any maskable` purpose and every entry declares `type` (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/**`, `public/pwa/**` · Src: [19], [5]
- **[PWA-DECLARED-SIZES-MATCH-PIXELS] Declared sizes match real pixels** — Every manifest icon and screenshot file has intrinsic dimensions equal to its declared `sizes` and a format matching its declared `type`.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [5], [6]
- **[PWA-DESCRIPTION-INSTALL-DIALOG-FIT] Description fits the install dialog** — The manifest description is a localized, meaningful text that fits the install dialog within its documented truncation limit and is not just the app name.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `shared/utils/helpers/pwa/**`, `app/i18n/locales/*/seo.json` · Src: [55], project: docs/pwa.md §1
- **[PWA-SHORTCUTS-VALID-ORDERED] Shortcuts are valid and ordered** — Every manifest shortcut has a localized `name`, a `url` inside `scope` and correctly sized icons, and the list is short and ordered by importance.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `shared/utils/helpers/pwa/**` · Src: [7]
- **[PWA-MANIFEST-LOCALE-STRATEGY-COHERENT] Manifest locale strategy is single and documented** — The manifest locale strategy is one documented choice (a single manifest built from the default locale, or per-locale manifest URLs); `id` and `start_url` are identical for every locale, and manifest `lang`/`dir` are never relied on for behaviour.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/**`, `nuxt.config.ts` · Src: [10], [3], project: docs/pwa.md §1
- **[PWA-PLUGIN-MANIFEST-DEFAULTS-OVERRIDDEN] Plugin manifest defaults are overridden** — The manifest configuration sets name, short name, description, theme colour, background colour, language, start URL and scope explicitly, so no plugin default value leaks into the built manifest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/**`, `nuxt.config.ts` · Src: [21]

## 2. Service-worker updates

- **[PWA-UPDATE-STRATEGY-DOCUMENTED] Update strategy is documented** — The registration strategy is a deliberate choice recorded in the decision doc: automatic update, which activates new workers immediately, comes with the documented reload consequence for an in-progress game, otherwise a prompt-based update flow is used; no service worker is enabled in development outside an explicit debugging session (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `docs/pwa.md` · Src: [15], [22], [11], project: docs/pwa.md §1
- **[PWA-UPDATE-PRESERVES-RUNNING-GAME] Update never destroys a running game** — With a game in progress, deploying a new worker and triggering an update check neither reloads the page nor loses the current question, score or buffer without user consent.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [15], [12]
- **[PWA-PROMPT-UI-WIRED] Prompt UI is wired** — When the registration strategy is prompt, the update-available state drives a visible, localized, non-modal refresh action that applies the update and a control that dismisses it (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [16], [17]
- **[PWA-PERIODIC-UPDATE-CHECKS] Long sessions get update checks** — Long game sessions receive periodic service-worker update checks, or the decision doc states why navigation-triggered checks suffice (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `docs/pwa.md` · Src: [16], [18], [11]
- **[PWA-OUTDATED-PRECACHES-CLEANED] Outdated precaches are cleaned** — Obsolete Workbox precaches are deleted on activation through an explicit cleanup setting, because the build tool does not enable it by default (verified: @vite-pwa/workbox-build 8.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [21], [14]
- **[PWA-WORKER-URL-STABLE] Service-worker URL is stable** — The worker is served at one unversioned URL, with no hash or version in its filename, and any change of the registration URL is handled as a breaking change with the old URL replaced by a kill-switch worker.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [11], [28]
- **[PWA-KILL-SWITCH-DOCUMENTED] Kill switch is documented** — The decision doc describes a no-op replacement worker served at the same URL (installs and activates immediately, takes control of clients, has no fetch handler) and how to deploy it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/pwa.md` · Src: [27]

## 3. Precache scope

- **[PWA-PRECACHE-GLOB-PATTERNS-NARROW] Precache glob patterns are narrow** — The precache glob configuration lists only the offline shell (the prerendered offline document, the entry stylesheet it links and self-hosted fonts) and never a catch-all or broad-extension pattern.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [25], [20], project: docs/pwa.md §2
- **[PWA-OFFLINE-SHELL-PRECACHED] Offline shell is precached** — The built worker's precache manifest contains the offline HTML entry, the entry stylesheet it links and the self-hosted fonts.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: high · Src: [25], [14]
- **[PWA-PRECACHE-NOTHING-BEYOND-SHELL] Nothing beyond the shell is precached** — The built worker's precache manifest contains no lazy script chunk, translation bundle, icon, image, screenshot, API URL or SSR page HTML other than the prerendered offline document.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [25], project: docs/pwa.md §2
- **[PWA-PRECACHE-BUDGET-RESPECTED] Precache stays within its budget** — The built worker's precache manifest stays within the entry-count and size budget documented in the decision doc.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [25], [26], project: docs/pwa.md §7
- **[PWA-FILE-SIZE-CAP-DELIBERATE] Per-file size cap is deliberate** — The maximum file size to precache is set explicitly below the tool default and oversized files are skipped with only a build warning instead of failing the build (verified: @vite-pwa/workbox-build 8.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [23], [25]
- **[PWA-NO-BUILD-ARTEFACTS-PRECACHED] No build artefacts are precached** — The precache manifest contains no source map, build manifest, unused payload file, coverage report or other report file.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [20], [25]

## 4. Runtime caching

- **[PWA-NAVIGATIONS-NETWORK-ONLY-FALLBACK] Navigations are network-only with a precached fallback** — Exactly one runtime route handles same-origin navigation requests with a network-only strategy and a precached offline fallback, and its URL matcher is self-contained because it is serialized into the worker.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [14], [25], project: docs/pwa.md §3
- **[PWA-NAVIGATE-FALLBACK-EXPLICIT-NULL] Navigation fallback is explicitly disabled** — The navigation-fallback setting is present and disabled, so no navigation route serves a cached document for online navigations (verified: @vite-pwa/nuxt 2.0).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [22], [14], project: docs/pwa.md §2
- **[PWA-BUILT-WORKER-NO-NAVIGATION-ROUTE] Built worker has no navigation route** — The built worker uses a network-only strategy with a precache-fallback plugin and registers no navigation route bound to the root document or an index document.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [14], project: docs/pwa.md §7
- **[PWA-NO-API-RESPONSE-CACHED-CONFIG] No API response is cached by configuration** — No runtime-caching entry matches API routes, translation data or any `POST` request, so API responses stay uncached as documented, because they depend on the locale cookie.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [13], [29], project: docs/pwa.md §5
- **[PWA-NO-API-RESPONSE-CACHED-ARTIFACT] No API response is cached in the built worker** — The built worker contains no route registration, cache name or cache write targeting API URLs.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [13], [29]
- **[PWA-FUTURE-API-CACHE-LOCALE-PARTITION] Future API caching partitions on locale** — When API runtime caching is introduced, cache keys partition on the locale dimension without relying on `Vary: Cookie`, responses marked `Set-Cookie`, `private` or `no-store` are never stored, and the decision doc is updated.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `docs/pwa.md` · Src: [29], project: docs/pwa.md §5
- **[PWA-CACHE-WRITES-STATUS-GUARDED] Cache writes are status-guarded** — Every runtime route that writes to a cache stores only `200` responses (and status `0` only for deliberate opaque requests), never 206, 3xx, 4xx or 5xx.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [13]
- **[PWA-RUNTIME-CACHES-BOUNDED] Runtime caches are bounded** — Every runtime route that writes to a cache sets a maximum entry count and a maximum age, with the rationale recorded in the decision doc.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [13], [31]

## 5. Offline UX

- **[PWA-OFFLINE-FALLBACK-SCRIPT-FREE] Offline fallback is prerendered and script-free** — The offline fallback page is prerendered without scripts and renders a title, an explanation and a native-link Retry usable without JavaScript.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `app/pages/offline/**` · Src: [32], [50], project: docs/pwa.md §3
- **[PWA-FALLBACK-DOCUMENT-NO-RUNTIME] Fallback document carries no runtime** — The prerendered offline document contains no application entry script, module preload or payload reference and links only the precached entry stylesheet and fonts.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [32], project: docs/pwa.md §3
- **[PWA-FALLBACK-COPY-LOCALIZED] Fallback copy is localized** — The fallback text comes from its own translation namespace rendered at prerender time with the build default locale, and the document's `<html lang>` equals that locale.
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [33], [32], project: docs/pwa.md §3
- **[PWA-OFFLINE-NAVIGATION-NO-REDIRECT-LOOP] Offline navigation neither redirects nor loops** — An offline navigation to an in-scope URL returns the precached fallback with status 200 while the requested URL stays in the address bar, with no HTTP redirect to the fallback and no self-fallback of the fallback.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [14], [32]
- **[PWA-CONNECTIVITY-INDICATOR-ACCESSIBLE] Connectivity indicator is accessible** — The connectivity indicator exposes a polite live-region status, pairs a localized word with a decorative icon (never colour alone) and ignores pointer events so it never covers game controls.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/shared/ui/OfflineStatusIndicator/**` · Src: [33], project: docs/pwa.md §4
- **[PWA-CONNECTIVITY-STATE-SSR-NEUTRAL] Connectivity state is SSR-neutral** — The connectivity state shows nothing before client mount and reads browser online/offline state only on the client (verified: @vueuse/core 15.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/ui/useConnectivityStatus/**` · Src: [24], project: docs/pwa.md §4
- **[PWA-OFFLINE-FETCH-FAILURES-RECOGNIZED] Offline fetch failures are recognized** — A game fetch failing while the browser is offline is classified as an offline failure rather than a generic API error and offers a manual Retry without automatic retry on reconnect.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/**` · Src: [33], project: docs/pwa.md §5
- **[PWA-OFFLINE-LIMITS-DOCUMENTED] Offline limits are documented** — The decision doc states the documented offline limits: what a first-ever offline visit, a fresh game and an in-progress game each do offline, and what a reload discards.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/pwa.md` · Src: [32], project: docs/pwa.md §3
- **[PWA-OFFLINE-MESSAGING-NON-BLOCKING] Offline messaging does not block play** — On a phone viewport during a question, the connectivity indicator and any offline-ready or update toast are non-modal, do not cover answer controls and never steal focus.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [33], [15]

## 6. Service-worker security

- **[PWA-WORKER-FILES-NOT-LONG-CACHED-CONFIG] Worker files are not long-cached by configuration** — No route rule applies `immutable` or a long `max-age` to the worker script, its Workbox runtime files or the manifest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [28], [29]
- **[PWA-WORKER-REVALIDATED-EVERY-CHECK] Worker is revalidated on every check** — The production worker script responds with `Cache-Control: no-cache` or `max-age=0` (optionally `must-revalidate`), never `immutable` or a long `max-age`.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [28], [29]
- **[PWA-WORKER-SCOPE-MINIMAL-SAME-ORIGIN] Worker scope is minimal and same-origin** — The worker is same-origin with root scope, no `Service-Worker-Allowed` header widens it, and the generated worker imports no cross-origin script.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `server/middleware/**` · Src: [30], [11], project: docs/pwa.md §6
- **[PWA-CACHE-STORAGE-NO-SENSITIVE-DATA] Cache Storage holds no sensitive data** — After a representative navigation through home, game, locale change and rules, Cache Storage lists only the Workbox precache and no stored request URL is an API route or a per-request SSR page.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [29], [31]
- **[PWA-SECURE-CONTEXT-REGISTRATION] Worker registers in a secure context** — On the production origin over HTTPS, the service worker activates and controls the page after one reload with no registration error.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [2], [16]
- **[PWA-NO-CSP-VIOLATION-PWA-RESOURCES] PWA resources raise no CSP violation** — Loading the home page in production and installing the worker produces no CSP violation for the worker script, the manifest or manifest icon URLs (directive content itself is owned by SEC).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [56], [5]

## 7. iOS / Safari

- **[PWA-APPLE-TOUCH-ICON-VALID] Apple touch icon is valid** — The Apple touch icon is a 180x180 opaque PNG linked from the app shell, taking precedence over manifest icons on iOS.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [34], [19]
- **[PWA-ICON-ARTWORK-VERSIONED-ON-CHANGE] Icon artwork is versioned on change** — When icon artwork changes, the files get new names or a version query, because the icon directory is served with an immutable long-lived cache policy.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `nuxt.config.ts`, `public/pwa/**` · Src: [29], [34]
- **[PWA-IOS-WEB-APP-META-CONSISTENT] iOS web-app meta tags are consistent** — The app shell emits the web-app-capable meta tags, a status-bar style paired with `viewport-fit=cover` and an app title equal to the documented site name, consistent with the standalone display mode.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `nuxt.config.ts` · Src: [36], [35], project: docs/pwa.md §1
- **[PWA-SAFE-AREA-INSETS-EDGE-CHROME] Edge-anchored chrome respects safe-area insets** — The viewport declares `viewport-fit=cover`, and every fixed or edge-anchored control pads with `env(safe-area-inset-*)`.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `app/**/*.vue`, `app/assets/css/**` · Src: [37], project: docs/pwa.md §1
- **[PWA-STANDALONE-LAYOUT-VERIFIED-IOS] Standalone layout is verified on iOS** — On a notched iPhone (device or Simulator), in Safari and as an installed standalone app, every primary screen and fixed control stays clear of the notch and home indicator, and rotation does not crop controls.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [36], [35], project: docs/pwa.md §1
- **[PWA-SAFARI-STORAGE-EVICTION-TOLERATED] Safari storage eviction is tolerated** — When client code persists state in script-writable storage, losing it after 7 days without interaction in a Safari tab leaves the app functional.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue` · Src: [38], [39]
- **[PWA-NO-BEFOREINSTALLPROMPT-ASSUMPTION] No beforeinstallprompt assumption** — Any install call-to-action is hidden where `beforeinstallprompt` is unsupported (iOS) or replaced by a localized Share → Add to Home Screen hint (verified: @vite-pwa/nuxt 1.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/**/*.vue` · Src: [16], [2]

## 8. PWA testing

- **[PWA-TEST-WORKER-ACTIVATION-ASSERTED] Worker activation is asserted** — A PWA acceptance scenario waits for the service worker to be ready and asserts the page is controlled after reload before any offline assertion.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/pwa/**`, `tests/acceptance/features/step-definitions/pwa/**` · Src: [40]
- **[PWA-TEST-OFFLINE-NAVIGATION] Offline navigation is tested** — A PWA scenario sets the browser context offline, navigates to an uncached in-scope URL and asserts the localized fallback renders with its stylesheet and Retry link.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/pwa/**`, `tests/acceptance/features/step-definitions/pwa/**` · Src: [32], [40]
- **[PWA-TEST-BUILT-WORKER-MANIFEST-ASSERTED] Built worker and manifest are asserted** — A PWA scenario inspects the built worker (offline entry present, only the offline shell within the documented budget, fallback plugin, no API route) and the manifest's required members and icon sizes.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/pwa/**`, `tests/acceptance/features/step-definitions/pwa/**` · Src: [14], [1], project: docs/pwa.md §7
- **[PWA-TEST-UPDATE-BEHAVIOUR] Update behaviour is tested** — A scenario simulates a new worker and asserts the documented update behaviour: the prompt is shown and accepted once under a prompt strategy, or no game state is lost under auto-update.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/pwa/**` · Src: [12], [17]
- **[PWA-TEST-NON-PWA-SCENARIOS-ISOLATED] Non-PWA scenarios are isolated from the worker** — Scenarios not tagged for PWA run in browser contexts that block service workers (or in a fresh context without a controlling worker), so cached responses cannot make them order-dependent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/**` · Src: [40], [41]
- **[PWA-NO-LIGHTHOUSE-PWA-SCORE-ASSERTED] No Lighthouse PWA score is asserted** — No CI job or script asserts a Lighthouse PWA category score (removed in Lighthouse 12); installability is asserted from manifest and worker artifacts instead.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `.github/workflows/**`, `package.json` · Src: [42], [43], [44]
- **[PWA-MANUAL-INSTALL-CHECK-BEFORE-RELEASE] Manual install check precedes releases** — Before a release that touches the manifest, icons or worker, the app installs from desktop Chrome and Android Chrome with the expected name, icon, splash colour and standalone window, verified in DevTools → Application.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [44], [42]

## 9. Browser support policy

- **[PWA-SUPPORT-MATRIX-DECLARED] Support matrix is declared** — The repository documents its supported browsers as a Baseline target or a Browserslist query, including Safari/iOS versions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/**`, `package.json` · Src: [45], [48]
- **[PWA-BUILD-TARGET-MATCHES-MATRIX] Build target matches the matrix** — The client build target equals the documented support matrix: Vite's default Baseline-widely-available target unless an explicit build target documents a different matrix (verified: vite 8.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [47]
- **[PWA-NO-ESNEXT-BUILD-TARGET] No esnext build target** — No client build option sets the target to `esnext` unless every supported browser parses all emitted syntax.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [47]
- **[PWA-MODERN-CSS-INSIDE-MATRIX] Modern CSS stays inside the matrix** — Every use of a modern CSS feature (for example `oklch()`, `color-mix()`, `:has()`, container queries, `@layer`, `@property` or nesting) is Baseline at the declared target or has an `@supports` fallback.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/assets/css/**`, `app/**/*.vue` · Src: [45], [46]
- **[PWA-MODERN-JS-APIS-FEATURE-DETECTED] Modern JS APIs are feature-detected** — Every client use of a recent JavaScript or browser API (for example `AbortSignal.any`, `structuredClone`, `scheduler.yield`, `navigator.connection`) is inside the matrix or guarded by a capability check, never by user-agent sniffing, and network-information fields are read only behind a support check.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.ts`, `app/**/*.vue` · Src: [49], [45]
- **[PWA-POLYFILL-POLICY-EXPLICIT] Polyfill policy is explicit** — The support documentation states either that no polyfills are used (Baseline target only) or lists each polyfill with conditional loading, and no polyfill is precached for every visitor.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/**`, `nuxt.config.ts` · Src: [49], [25]

## 10. Compatibility verification

- **[PWA-MANUAL-COMPATIBILITY-CHECKLIST-RUN] Manual compatibility checklist is run before releases** — A repeatable checklist covering install, standalone launch, safe areas, offline fallback, update behaviour, storage loss and a private-browsing run on real iOS Safari and Android Chrome, plus the iOS/iPadOS Home Screen web-app path, is run before releases touching PWA paths, and a core-flow pass in current desktop Safari and Firefox is run before releases changing CSS baseline features or the worker.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [36], [35], [31]
- **[PWA-HOVER-STYLES-CAPABILITY-GATED] Hover styles are gated by capability** — Every custom hover-dependent rule is wrapped in a hover-capability media query (with a pointer-precision query where precision matters), so coarse-pointer devices never get stuck hover states.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/**` · Src: [51]

## 11. Progressive enhancement

- **[PWA-SSR-HTML-USABLE-WITHOUT-JS] SSR HTML is usable without JavaScript** — The initial HTML of every primary page contains readable headings, copy and navigation links, not an empty app shell.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [50], [49]
- **[PWA-ENTRY-SCRIPT-FAILURE-NO-BLANK-PAGE] Entry script failure is not a blank page** — With application script requests blocked, public pages still show their server-rendered content instead of a white screen.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [50], [49]
- **[PWA-BLOCKED-STORAGE-NO-CRASH] Blocked storage does not crash the app** — Every client access to `localStorage`, `sessionStorage` or IndexedDB is wrapped to survive blocked storage, Safari private mode, zero quota and `QuotaExceededError`, with an in-memory fallback.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue` · Src: [31], [39]

## 12. Platform preferences

- **[PWA-DARK-COLOR-SCHEME-CONSISTENT-LAUNCH] Dark colour scheme is consistent at launch** — The document declares `color-scheme: dark`, the theme-colour meta tag and the manifest theme and background colours all equal the dark app background from one shared constant, the manifest categories include `games`, and launching the installed app or cold-loading the home page shows the dark background from the first frame.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/assets/css/**`, `nuxt.config.ts` · Src: [53]

## 13. Platinum aims

- **[PWA-RICH-INSTALL-UI-SCREENSHOTS] Manifest supplies richer install UI screenshots** — The manifest declares localized screenshots for both narrow and wide form factors so the install dialog renders the richer install UI.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `shared/utils/helpers/pwa/**`, `public/pwa/**` · Src: [55], [6]
- **[PWA-INSTALL-IDENTITY-GUARDED-BY-TEST] Install identity is guarded by an automated test** — An automated test fails when the manifest `id`, `start_url` or `scope` changes, so a breaking install change cannot ship unnoticed.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `tests/acceptance/features/pwa/**`, `tests/acceptance/features/step-definitions/pwa/**` · Src: [54], [4]

## Sources

[1] What does it take to be installable? — https://web.dev/articles/install-criteria — fetched 2026-10-31 (last updated 2024-09-19)
[2] MDN Making PWAs installable — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable — fetched 2026-10-31 (current)
[3] MDN Web application manifest — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest — fetched 2026-10-31 (last modified 2025-08-08)
[4] MDN id (manifest member) — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/id — fetched 2026-10-31 (last modified 2025-05-05)
[5] MDN icons (manifest member) — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/icons — fetched 2026-10-31 (last modified 2025-06-23)
[6] MDN screenshots (manifest member) — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/screenshots — fetched 2026-10-31 (last modified 2025-06-23)
[7] MDN shortcuts — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/shortcuts — fetched 2026-10-31 (current)
[8] MDN start_url — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/start_url — fetched 2026-10-31 (current)
[9] MDN scope — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/scope — fetched 2026-10-31 (current)
[10] MDN Localize an app manifest — https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/How_to/Localize_an_app_manifest — fetched 2026-10-31 (current)
[11] The service worker lifecycle — https://web.dev/articles/service-worker-lifecycle — fetched 2026-10-31 (last updated 2016-09-29)
[12] Handling service worker updates with immediacy — https://developer.chrome.com/docs/workbox/handling-service-worker-updates/ — fetched 2026-10-31 (last updated 2021-12-07)
[13] Strategies for service worker caching — https://developer.chrome.com/docs/workbox/caching-strategies-overview/ — fetched 2026-10-31 (last updated 2021-09-24)
[14] workbox-precaching — https://developer.chrome.com/docs/workbox/modules/workbox-precaching/ — fetched 2026-10-31 (last updated 2017-11-27)
[15] Vite PWA Automatic reload — https://github.com/vite-pwa/docs/blob/main/guide/auto-update.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1.1)
[16] Vite PWA Nuxt integration — https://github.com/vite-pwa/docs/blob/main/frameworks/nuxt.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1.1)
[17] Vite PWA Prompt for new content — https://vite-pwa-org.netlify.app/guide/prompt-for-update — fetched 2026-10-31 (docs v1.2.0)
[18] Vite PWA Periodic Service Worker Updates — https://vite-pwa-org.netlify.app/guide/periodic-sw-updates — fetched 2026-10-31 (docs v1.2.0)
[19] Vite PWA Minimal Requirements — https://github.com/vite-pwa/docs/blob/main/guide/pwa-minimal-requirements.md — fetched 2026-10-31 (@vite-pwa/nuxt 1.1.1)
[20] Vite PWA Service Worker Precache — https://vite-pwa-org.netlify.app/guide/service-worker-precache — fetched 2026-10-31 (docs v1.2.0)
[21] vite-plugin-pwa resolved options (source) — https://github.com/vite-pwa/vite-plugin-pwa/blob/main/src/options.ts — fetched 2026-10-31 (vite-plugin-pwa 1.3.0)
[22] @vite-pwa/nuxt Workbox config (source) — https://github.com/vite-pwa/nuxt/blob/main/src/utils/config.ts — fetched 2026-10-31 (@vite-pwa/nuxt 1.1.1)
[23] workbox-build — https://developer.chrome.com/docs/workbox/modules/workbox-build — fetched 2026-10-31 (workbox-build 7.4.1)
[24] VueUse useNetwork — https://github.com/vueuse/vueuse/blob/main/packages/core/useNetwork/index.md — fetched 2026-10-31 (@vueuse/core 15.0.0)
[25] Precaching dos and don'ts — https://developer.chrome.com/docs/workbox/precaching-dos-and-donts/ — fetched 2026-10-31 (last updated 2021-11-04)
[26] Expectations around service worker deployment — https://developer.chrome.com/docs/workbox/service-worker-deployment/ — fetched 2026-10-31 (last updated 2021-10-20)
[27] Removing buggy service workers — https://developer.chrome.com/docs/workbox/remove-buggy-service-workers/ — fetched 2026-10-31 (last updated 2021-10-20)
[28] Fresher service workers, by default — https://developer.chrome.com/blog/fresher-sw — fetched 2026-10-31 (last updated 2019-09-19)
[29] MDN HTTP caching — https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching — fetched 2026-10-31 (current)
[30] MDN Service-Worker-Allowed — https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Service-Worker-Allowed — fetched 2026-10-31 (current)
[31] MDN Storage quotas and eviction criteria — https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria — fetched 2026-10-31 (current)
[32] Create an offline fallback page — https://web.dev/articles/offline-fallback-page — fetched 2026-10-31 (last updated 2020-09-24)
[33] Offline UX design guidelines — https://web.dev/articles/offline-ux-design-guidelines — fetched 2026-10-31 (last updated 2016-11-10)
[34] Web Push for Web Apps on iOS and iPadOS — https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/ — fetched 2026-10-31 (2023-02-16)
[35] WebKit Features in Safari 26.0 — https://webkit.org/blog/17333/webkit-features-in-safari-26-0/ — fetched 2026-10-31 (2025-09-15)
[36] Make your PWA feel more like an app — https://web.dev/articles/app-like-pwas — fetched 2026-10-31 (published 2020-06-15)
[37] MDN env() CSS function — https://developer.mozilla.org/en-US/docs/Web/CSS/env — fetched 2026-10-31 (last modified 2026-10-08)
[38] WebKit Full Third-Party Cookie Blocking and More — https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more — fetched 2026-10-31 (2020-03-24)
[39] WebKit Updates to Storage Policy — https://webkit.org/blog/14403/updates-to-storage-policy/ — fetched 2026-10-31 (2023-08-10)
[40] Playwright Service Workers — https://playwright.dev/docs/service-workers — fetched 2026-10-31 (2026)
[41] Playwright Network — https://playwright.dev/docs/network — fetched 2026-10-31 (2026)
[42] What's new in DevTools, Chrome 126 — https://developer.chrome.com/blog/new-in-devtools-126 — fetched 2026-10-31 (2024, Lighthouse 12.0.0)
[43] Lighthouse v12.0.0 release notes — https://github.com/GoogleChrome/lighthouse/releases/tag/v12.0.0 — fetched 2026-10-31 (2024-04-22)
[44] Revisiting Chrome's installability criteria — https://developer.chrome.com/blog/update-install-criteria — fetched 2026-10-31 (last updated 2023-12-05)
[45] web.dev Baseline — https://web.dev/baseline — fetched 2026-10-31 (current)
[46] web-features README — https://github.com/web-platform-dx/web-features — fetched 2026-10-31 (current)
[47] Vite Build Options (build.target) — https://vite.dev/config/build-options.html#build-target — fetched 2026-10-31 (vite 8.3.5)
[48] Browserslist — https://browsersl.ist/ — fetched 2026-10-31 (current)
[49] Progressively enhance your Progressive Web App — https://web.dev/articles/progressively-enhance-your-pwa — fetched 2026-10-31 (published 2020-06-29)
[50] What makes a good Progressive Web App? — https://web.dev/articles/pwa-checklist — fetched 2026-10-31 (last updated 2024-09-19)
[51] MDN hover media feature — https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/hover — fetched 2026-10-31 (current)
[53] MDN color-scheme — https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme — fetched 2026-10-31 (last modified 2026-07-21)
[54] How Chrome handles updates to the web app manifest — https://web.dev/articles/manifest-updates — fetched 2026-10-31 (last updated 2024-09-19)
[55] How to add Richer Install UI — https://web.dev/articles/web-apps/richer-install-ui — fetched 2026-10-31 (last updated 2026-10-30)
[56] MDN CSP: worker-src — https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/worker-src — fetched 2026-10-31 (current)
