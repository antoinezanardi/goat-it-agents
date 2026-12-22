# I18N — Internationalization & localization

Whether every user-facing surface of the Goat It quiz game works correctly in every supported locale under the documented locale strategy: translation completeness and parity, no hardcoded copy, message design, locale-aware formatting and sorting, `lang`/`dir` declaration, cookie-based locale negotiation and persistence, the language switcher, message loading, layout resilience to text expansion, translation quality, and localized content, manifest, offline and error-page texts. It also covers the i18n tests that guard all of these.

The professional bar is that all locales stay in lockstep with the source locale, no user-visible text is literal or assembled from fragments, formatting follows the active locale, the server and the client resolve the same locale from an explicit user choice, and the guarding tests fail the pipeline on any drift.

**Decision doc:** `docs/i18n.md` (section `## GOAT audit decisions`).

**Not in this category:** hreflang, canonical, sitemap, `og:locale` and locale indexing → SEO · i18n module configuration correctness (per-request cost, locale-loader constraints) → STACK · translated HTML rendered as raw HTML, message escaping → SEC · locale cookie flags → SEC · manifest validity, icons and install behavior → PWA · switcher keyboard operability, focus and contrast → A11Y · microcopy tone within one locale → UX · bundle-size budgets → PERF. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Hardcoded text](#1-hardcoded-text)
- [2. Message design](#2-message-design)
- [3. Formatting](#3-formatting)
- [4. Language and direction attributes](#4-language-and-direction-attributes)
- [5. Locale negotiation and persistence](#5-locale-negotiation-and-persistence)
- [6. Localized content](#6-localized-content)
- [7. i18n testing](#7-i18n-testing)
- [8. Translation quality](#8-translation-quality)
- [9. Layout resilience](#9-layout-resilience)
- [10. Completeness and parity](#10-completeness-and-parity)
- [11. Message loading](#11-message-loading)
- [Sources](#sources)

## 1. Hardcoded text

- **[I18N-HEAD-META-FOLLOWS-LOCALE] Head metadata follows a locale switch** — Head and SEO meta values that carry translated text are reactive, so a client-side switch updates the title and meta descriptions, and the page's `inLanguage` uses the active locale's BCP 47 tag; structured-data text follows the documented schema reactivity decision in docs/seo.md.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/pages/**/*.vue` · Src: [6], project: docs/seo.md §3

## 2. Message design

- **[I18N-FRENCH-TYPOGRAPHY] French punctuation spacing follows typographic rules** — In French messages and French content, `;`, `!` and `?` are preceded by a narrow no-break space, `:` by a no-break space, and guillemets are separated from their text by a no-break space; a plain space is a failure.
  Evidence: `command` · Diff: ✗ · Severity: low · Look: `app/i18n/locales/fr/*.json`, `content/fr/**` · Src: [14], [15]
- **[I18N-FALLBACK-WARNINGS-NOT-SILENCED] Fallback warnings are not silenced** — Fallback formatting stays disabled and missing-translation and fallback warnings are not silenced globally without a documented replacement (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/**` · Src: [21], [20], [19], project: docs/i18n.md
- **[I18N-NO-HTML-IN-MESSAGES] Message compilation stays strict about HTML** — Locale files contain no HTML tags, strict message compilation is enabled explicitly (disabled only with HTML escaping enabled) and the build log reports no HTML-in-message warning, because HTML in static locale files only produces a build warning with the module defaults (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/i18n/locales/**`, `nuxt.config.ts` · Src: [10]
- **[I18N-SYNTAX-CHARS-ESCAPED] Message-syntax special characters are escaped** — Literal message-syntax characters in copy (braces, at sign, dollar sign, pipe) use literal interpolation or the supported backslash escapes (verified: vue-i18n 11.4).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/i18n/locales/**` · Src: [22]

## 3. Formatting

- **[I18N-SSR-DATE-TIMEZONE-DECLARED] Server-rendered dates declare their time zone** — A date formatted during SSR and again on the client declares its time zone, so both render the same value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/utils/**/*.ts` · Src: [3], [2]

## 4. Language and direction attributes

- **[I18N-SSR-HTML-LANG-RESOLVED] Server-rendered html lang matches the resolved locale** — For every supported locale set through the locale cookie, the server-rendered `<html lang>` equals that locale's configured BCP 47 language tag; a request without the cookie gets the default locale's tag.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [12], project: docs/seo.md §1
- **[I18N-LOCALES-DECLARE-BCP47] Every locale declares a BCP 47 language** — Each configured locale declares a code, a name and a language that is a BCP 47 tag with region (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [10], [6]

## 5. Locale negotiation and persistence

- **[I18N-BROWSER-DETECTION-DISABLED] Automatic browser-language detection is disabled** — Automatic browser-language detection is disabled in the module, because detection is on by default and any object value re-enables it; browser languages only feed the locale suggestion (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [5], [10], project: docs/architecture.md §4.7
- **[I18N-SUGGESTION-NEEDS-CONSENT] The suggestion never switches without consent** — With no valid locale cookie and a supported browser language that differs from the current locale, only a suggestion prompt appears; declining or closing it leaves the active locale unchanged and stores the current locale, and only accepting changes the locale. With a valid locale cookie, no suggestion appears and no locale change fires on mount, whatever the browser languages report.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5], [11], project: docs/seo.md §1
- **[I18N-CHOICE-PERSISTED-COOKIE] The locale cookie carries the choice** — The locale cookie is written with the documented shared cookie options and only by the switcher and the suggestion flow; with browser detection disabled the module manages no locale cookie, so the locale-setting call alone does not persist the choice (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/shared/core/localization/**`, `app/composables/ui/useLocaleSuggestion/**`, `app/app.constants.ts` · Src: [7], [10], project: docs/architecture.md §4.7
- **[I18N-SERVER-LOCALE-FROM-COOKIE] The server derives the locale from the cookie** — The server resolves the request locale from the locale cookie, falling back to the configured default for a missing, unsupported or malformed value; every upstream call forwards an `Accept-Language` built from the same cookie and default locale, and the incoming request's `Accept-Language` is never forwarded.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/plugins/locale-detector/**`, `shared/utils/helpers/locale/**` · Src: [8], project: docs/architecture.md §4.7
- **[I18N-SSR-HYDRATION-SAME-LOCALE] SSR and hydration resolve the same locale** — For each cookie locale, the hydrated page shows no text swap and logs no hydration-mismatch warning, and no client code rewrites the locale during hydration.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [5], [9]
- **[I18N-SET-LOCALE-API-ONLY] Locale changes go through the module API** — Locale changes call the i18n module's locale-setting function, which loads messages and triggers hooks, and no production code assigns the active locale directly (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/composables/**/*.ts`, `app/plugins/**` · Src: [7]

## 6. Localized content

- **[I18N-CONTENT-TREE-PARITY] Content trees match across locales** — Every content file of the source locale exists at the same relative path in every other locale's content tree.
  Evidence: `command` · Diff: ✗ · Severity: high · Look: `content/**` · Src: [16]
- **[I18N-COLLECTION-PER-LOCALE] Each locale has its own content collection** — The content configuration defines a content collection and a changelog collection for every supported locale, each including only that locale's files, and pages query the collection of the active locale (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content.config.ts`, `app/pages/**/*.vue`, `app/components/domain/changelog/**` · Src: [16]
- **[I18N-CONTENT-FRONTMATTER-LOCALIZED] Content frontmatter is localized** — Every content file's frontmatter title and description are written in the file's locale, and changelog version and date match the source-locale file.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/**` · Src: [16], [6]
- **[I18N-MANIFEST-TEXTS-LOCALIZED] Manifest texts come from translations and are localized** — The web app manifest takes its name, description and shortcut labels from the default locale's translation files, never literals, and sets its language; a single default-locale manifest or a per-locale manifest is the documented strategy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/manifest/**`, `nuxt.config.ts` · Src: [13], project: docs/pwa.md §1
- **[I18N-OFFLINE-PAGE-LOCALIZED] Offline page copy is localized** — The offline page renders only offline-namespace keys and is prerendered in the build default locale, and the build-time and runtime default locales match.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/offline/**`, `app/i18n/locales/*/offline.json`, `nuxt.config.ts` · Src: project: docs/pwa.md §3
- **[I18N-ERROR-PAGES-LOCALIZED] Error pages are localized** — A 404 and a 500 response rendered with a non-default locale cookie show translated copy, never the framework's default English error page.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [4]

## 7. i18n testing

- **[I18N-ACCEPTANCE-HTML-LANG] Acceptance covers html lang** — Acceptance scenarios assert `<html lang>` for the default locale, for a cookie-set locale and after a runtime switch.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/seo/seo-html-lang.feature` · Src: [12], [6]
- **[I18N-ACCEPTANCE-SWITCH-PERSIST] Acceptance covers switching and persistence** — An acceptance scenario switches locale, asserts that visible copy changes, reloads, and asserts the locale persisted through the cookie.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**/*.feature` · Src: [7]
- **[I18N-ACCEPTANCE-NO-AUTO-SWITCH] Acceptance covers no auto-switch on first visit** — An acceptance scenario with a supported non-default browser language and no cookie asserts that the page renders in the default locale and shows only the dismissible suggestion.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/locale-suggestion/*.feature` · Src: [5], [11]

## 8. Translation quality

- **[I18N-SOURCE-LOCALE-AUTHORED] The source locale is the only hand-authored locale** — Only the source locale's message and content files are authored by hand, and the other locales derive from it through the documented translation workflow; a diff that adds or rewords a key in a derived locale without the matching source-locale change is a finding.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/locales/fr/*.json`, `content/fr/**` · Src: [17], project: docs/i18n.md

## 9. Layout resilience

- **[I18N-EXPANSION-NAMED-SURFACES] The named surfaces tolerate expansion** — At 320 px and desktop widths, the longest-text locales render home, rules, the game action bar, sidebar, settings, filters and toasts without overflow, clipping or overlap, within the documented expansion budget.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [23], [17], project: docs/i18n.md

## 10. Completeness and parity

- **[I18N-NAMESPACE-REGISTERED-ALL-LOCALES] Every namespace is registered for every locale** — Every namespace file is registered in the file list of each configured locale, because an unregistered file is never loaded for that locale (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `app/i18n/locales/**` · Src: [18], [10]

## 11. Message loading

- **[I18N-LAZY-PER-LOCALE-MESSAGES] Messages load lazily per locale** — Every locale loads its messages through the module's per-locale file list, with no inlined messages config and no message functions in locale files, so only the active locale's messages are fetched (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/**` · Src: [18], [10]
- **[I18N-BUILT-MESSAGES-HASHED] Built message files are hashed and outside client chunks** — The built output keeps messages out of client chunks and only in content-hashed per-locale message files, so a translation fix is never masked by a stale immutable cache (verified: @nuxtjs/i18n 10.6).
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [18], [10]

## Sources

[1] Declaring language in HTML (W3C i18n Q&A) — https://www.w3.org/International/questions/qa-html-language-declarations — fetched 2026-10-31 (no date shown)
[2] Intl (MDN) — https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl — fetched 2026-10-31 (last modified 2025-09-24)
[3] Datetime Formatting (Vue I18n) — https://vue-i18n.intlify.dev/guide/essentials/datetime.html — fetched 2026-10-31 (Vue I18n v11 docs)
[4] Installation (Nuxt I18n) — https://i18n.nuxtjs.org/docs/getting-started — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[5] Browser language detection (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/browser-language-detection — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[6] SEO (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/seo — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[7] Lang Switcher (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/lang-switcher — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[8] Server-Side Translations (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/server-side-translations — fetched 2026-10-31 (@nuxtjs/i18n 10.6, experimental)
[9] Usage (Nuxt I18n) — https://i18n.nuxtjs.org/docs/getting-started/usage — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[10] Options (Nuxt I18n docs source) — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/04.api/00.options.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[11] Accept-Language used for locale setting (W3C i18n Q&A) — https://www.w3.org/International/questions/qa-accept-lang-locales — fetched 2026-10-31 (no date shown)
[12] lang HTML global attribute (MDN) — https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/lang — fetched 2026-10-31 (last modified 2026-09-08)
[13] Web Application Manifest (W3C Working Draft) — https://www.w3.org/TR/appmanifest/ — fetched 2026-10-31 (WD 2026-10-26)
[14] Espace insécable (Wikipédia FR) — https://fr.wikipedia.org/wiki/Espace_ins%C3%A9cable — fetched 2026-10-31 (oldid 240875105)
[15] Punctuation and typography (Le Conjugueur, Le Figaro) — https://leconjugueur.lefigaro.fr/ukponctuationtypographie.php — fetched 2026-10-31 (no revision date)
[16] Nuxt i18n module integration (Nuxt Content) — https://content.nuxt.com/docs/integrations/i18n — fetched 2026-10-31 (@nuxt/content 3.16)
[17] Localization best practices for developers (Mozilla l10n) — https://mozilla-l10n.github.io/documentation/localization/dev_best_practices.html — fetched 2026-10-31 (main branch)
[18] Lazy-load translations (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/lazy-load-translations — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[19] Vue I18n Configuration (Nuxt I18n) — https://i18n.nuxtjs.org/docs/getting-started/vue-i18n — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[20] Locale fallback (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/locale-fallback — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[21] Fallbacking (Vue I18n) — https://vue-i18n.intlify.dev/guide/essentials/fallback.html — fetched 2026-10-31 (Vue I18n docs)
[22] Message Format Syntax (Vue I18n docs source) — https://github.com/intlify/vue-i18n/blob/v11.4.8/docs/guide/essentials/syntax.md — fetched 2026-10-31 (vue-i18n 11.4; escape sequences from v11.3)
[23] Text size in translation (W3C i18n) — https://www.w3.org/International/articles/article-text-size — fetched 2026-10-31 (no date shown)
