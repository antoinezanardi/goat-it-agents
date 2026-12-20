# I18N — Internationalization & localization

Whether every user-facing surface of the Goat It quiz game works correctly in every supported locale under the documented locale strategy: translation completeness and parity, no hardcoded copy, message design, locale-aware formatting and sorting, `lang`/`dir` declaration, cookie-based locale negotiation and persistence, the language switcher, message loading, layout resilience to text expansion, translation quality, and localized content, manifest, offline and error-page texts. It also covers the i18n tests that guard all of these.

The professional bar is that all locales stay in lockstep with the source locale, no user-visible text is literal or assembled from fragments, formatting follows the active locale, the server and the client resolve the same locale from an explicit user choice, and the guarding tests fail the pipeline on any drift. Platinum aims (section 14) add proactive layout and plural-coverage targets beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/i18n.md` (section `## GOAT audit decisions`).

**Not in this category:** hreflang, canonical, sitemap, `og:locale` and locale indexing → SEO · i18n module configuration correctness (per-request cost, locale-loader constraints) → STACK · translated HTML rendered as raw HTML, message escaping → SEC · locale cookie flags → SEC · manifest validity, icons and install behavior → PWA · switcher keyboard operability, focus and contrast → A11Y · microcopy tone within one locale → UX · bundle-size budgets → PERF. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Completeness and parity](#1-completeness-and-parity)
- [2. Hardcoded text](#2-hardcoded-text)
- [3. Message design](#3-message-design)
- [4. Formatting](#4-formatting)
- [5. Sorting](#5-sorting)
- [6. Language and direction attributes](#6-language-and-direction-attributes)
- [7. Locale negotiation and persistence](#7-locale-negotiation-and-persistence)
- [8. Language switcher](#8-language-switcher)
- [9. Message loading](#9-message-loading)
- [10. Layout resilience](#10-layout-resilience)
- [11. Translation quality](#11-translation-quality)
- [12. Localized content](#12-localized-content)
- [13. i18n testing](#13-i18n-testing)
- [14. Platinum aims](#14-platinum-aims)
- [Sources](#sources)

## 1. Completeness and parity

- **[I18N-KEY-SET-PARITY] Key sets match across locales** — Flattening every namespace file, the key set of each non-source locale equals that of the source locale in both directions: zero missing keys, zero extra keys.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Look: `app/i18n/locales/**`, `app/i18n/specs/*.translations.spec.ts` · Src: [15], project: docs/unit-testing.md §6.11
- **[I18N-NAMESPACE-REGISTERED-ALL-LOCALES] Every namespace is registered for every locale** — Every namespace file is registered in the file list of each configured locale, because an unregistered file is never loaded for that locale (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `app/i18n/locales/**` · Src: [18], [24]
- **[I18N-NO-EMPTY-VALUES] Locale files hold no empty values** — No value in any locale file, the source locale included, is empty or whitespace-only.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Look: `app/i18n/locales/**` · Src: [5]
- **[I18N-NO-UNTRANSLATED-COPIES] Prose is translated in every locale** — Every key whose source value is prose has a different value in every other locale, except entries on the documented allowlist of brand names, proper nouns, code-like tokens and format-only keys.
  Evidence: `command` · Diff: ✗ · Severity: high · Look: `app/i18n/locales/**` · Src: [5], project: docs/i18n.md
- **[I18N-PLACEHOLDER-PARITY] Placeholders match across locales per key** — For each key, the multisets of named placeholders, list placeholders, linked-message references and plural branches are identical in all locales.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Look: `app/i18n/locales/**` · Src: [12]
- **[I18N-CALLSITES-SUPPLY-PLACEHOLDERS] Call sites supply every placeholder** — Every translation call passes a value for each placeholder of its message and passes no named parameter the message does not use.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.vue`, `app/composables/**/*.ts` · Src: [12]
- **[I18N-PLURAL-CLDR-FORMS] Plural forms follow CLDR** — Every pluralized key renders the CLDR-correct form at 0, 1 and 2 in each locale; keys that can receive multiples of 1,000,000 also carry the CLDR `many` branch where the locale has one, or the code documents a floor that makes such counts unreachable (verified: vue-i18n 11.4).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/locales/**`, `nuxt.config.ts` · Src: [7], [8]
- **[I18N-MISSING-KEYS-NEVER-RAW] Missing keys never render raw** — When a key is missing in the active locale, the user sees a translation from the configured fallback locale, never the raw key path; fallback formatting stays disabled and missing/fallback warnings are not silenced globally without a replacement (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/**` · Src: [13], [21], [22]

## 2. Hardcoded text

- **[I18N-NO-HARDCODED-TEXT] User-facing text is never hardcoded** — Every user-visible string in single-file components resolves through the translation API, including template text, accessible labels and descriptions, titles, alt text, placeholders, labels, toast and modal copy, and head title and description values; only the site name, icon names and non-linguistic tokens are exempt.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/App.vue` · Src: [1], [29], project: AGENTS.md
- **[I18N-SCRIPT-COPY-KEYED] Script-produced copy is keyed** — Composables, utilities and constants that produce user-visible text return translation keys or call the translation API, and contain no literal prose in any language.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/**/*.ts`, `app/utils/**/*.ts`, `app/**/*.constants.ts` · Src: [1], project: AGENTS.md
- **[I18N-HEAD-META-FOLLOWS-LOCALE] Head metadata follows a locale switch** — Head, SEO-meta and structured-data values that carry translated text are reactive, so a client-side switch updates the title, meta descriptions and JSON-LD text, and the page's `inLanguage` uses the active locale's BCP 47 tag.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/pages/**/*.vue` · Src: [17]
- **[I18N-SERVER-ERRORS-KEYED] Server-surfaced errors are keyed** — The UI never displays upstream or server status-message prose; upstream error codes resolve to translation keys present in every locale, with an HTTP-status fallback key when no code is present.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-error/**`, `app/i18n/locales/*/errors.json`, `app/composables/**/*.ts` · Src: [20], project: docs/security.md
- **[I18N-UI-LIBRARY-FOLLOWS-LOCALE] UI library strings follow the active locale** — The UI library's built-in labels and component date formats follow the active locale, either by inheriting it from the i18n module or through a reactive binding, and are never frozen to one language by a static value (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue` · Src: [35]

## 3. Message design

- **[I18N-NO-SENTENCE-ASSEMBLY] Sentences are never assembled** — Each message is a complete sentence or paragraph with named placeholders where word order can differ; templates never build one sentence from several keys and variables, keys are never concatenated in script, and positional placeholders are reserved for lists.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.vue`, `app/composables/**/*.ts` · Src: [1], [5]
- **[I18N-NO-HTML-IN-MESSAGES] Messages contain no HTML markup** — Locale files contain no HTML tags and the strict-message compilation option is not disabled; with the module defaults, HTML in static locale files only produces a build warning, so the build log is checked for that warning (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/i18n/locales/**`, `nuxt.config.ts` · Src: [24]
- **[I18N-COMPONENT-INTERPOLATION-MARKUP] Inline markup uses component interpolation** — Links, emphasis or components inside a translated sentence use component interpolation with named slots, never keys split around the element.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue` · Src: [11]
- **[I18N-SYNTAX-CHARS-ESCAPED] Message-syntax special characters are escaped** — Literal message-syntax characters in copy (braces, at sign, dollar sign, pipe) use literal interpolation or the supported backslash escapes (verified: vue-i18n 11.4).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/i18n/locales/**` · Src: [12]
- **[I18N-FRENCH-TYPOGRAPHY] French punctuation spacing follows typographic rules** — In French messages and French content, `;`, `!` and `?` are preceded by a narrow no-break space, `:` by a no-break space, and guillemets are separated from their text by a no-break space; a plain space is a failure.
  Evidence: `command` · Diff: ✗ · Severity: low · Look: `app/i18n/locales/fr/*.json`, `content/fr/**` · Src: [31], [32]

## 4. Formatting

- **[I18N-DATES-LOCALE-AWARE] Dates render through a locale-aware formatter** — User-visible dates render through a locale-aware formatter bound to the active locale, never a locale-less default and never a hand-built pattern; a date formatted during SSR and again on the client declares its time zone so both render the same value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/utils/**/*.ts` · Src: [9], [6]
- **[I18N-NUMBERS-LISTS-INTL] Numbers, percentages and lists render through Intl** — User-visible counts, percentages and enumerations render through locale-aware number and list formatters, with the percent style for percentages; no fixed-decimal conversion, no hand-built separators or percent suffixes, and no plain array join standing in for a localized list.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/utils/**/*.ts` · Src: [10], [6]

## 5. Sorting

- **[I18N-LOCALE-AWARE-COLLATION] Sorting and search use locale-aware collation** — User-visible alphabetical lists sort with a collator bound to the active locale and re-sort on locale change; free-text search ignores case and accent differences so `e` matches `é` and `è`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `app/utils/**/*.ts`, `app/components/**/*.vue` · Src: [33]

## 6. Language and direction attributes

- **[I18N-SSR-HTML-LANG-RESOLVED] Server-rendered html lang matches the resolved locale** — For every supported locale set through the locale cookie, the server-rendered `<html lang>` equals that locale's configured BCP 47 language tag; a request without the cookie gets the default locale's tag.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [2], [29], project: docs/seo.md §1
- **[I18N-HTML-LANG-UPDATES-ON-SWITCH] html lang updates on client switch** — After a switch through the locale selector or the locale-suggestion prompt, `<html lang>` equals the new locale's tag without a reload.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [17], [29]
- **[I18N-LOCALES-DECLARE-BCP47] Every locale declares a BCP 47 language** — Each configured locale declares a code, a name and a language that is a BCP 47 tag with region, because the module's SEO features generate `lang` from it (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [24], [17]
- **[I18N-ENDONYMS-CARRY-LANG] Endonyms and foreign-language surfaces carry lang** — Each language option in every switcher exposes its endonym inside an element carrying that locale's `lang`, and any surface rendered in a different language than the page carries that locale's `lang` too.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/shared/core/localization/**`, `app/components/domain/game/GameSettingsModal/**` · Src: [29], [2]
- **[I18N-DIRECTION-FROM-CONFIG] Text direction comes from locale configuration** — Text direction derives from the locale configuration and never from a CSS direction property; text containers use logical utilities rather than physical left/right ones, so a future right-to-left locale needs no layout rewrite.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/**`, `nuxt.config.ts` · Src: [3], [24]

## 7. Locale negotiation and persistence

- **[I18N-BROWSER-DETECTION-DISABLED] Automatic browser-language detection is disabled** — Automatic browser-language detection is disabled in the module, because detection is on by default and any object value re-enables it; browser languages only feed the locale suggestion (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [16], [24], project: docs/architecture.md §4.7
- **[I18N-SUGGESTION-NEEDS-CONSENT] The suggestion never switches without consent** — With no valid locale cookie and a supported browser language that differs from the current locale, only a suggestion prompt appears; declining or closing it leaves the active locale unchanged and stores the current locale, and only accepting changes the locale. With a valid locale cookie, no suggestion appears and no locale change fires on mount, whatever the browser languages report.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [16], [28], project: docs/seo.md §1
- **[I18N-SET-LOCALE-API-ONLY] Locale changes go through the module API** — Locale changes call the module's locale-setting function, which loads messages and triggers hooks, and no production code assigns the active locale directly (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/composables/**/*.ts`, `app/plugins/**` · Src: [19]
- **[I18N-CHOICE-PERSISTED-COOKIE] The locale choice persists in the locale cookie** — Every user-initiated switch writes the locale cookie with the documented shared cookie options, and only the switcher and the suggestion flow write it; with browser detection disabled the module manages no locale cookie, so the locale-setting call alone does not persist the choice (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/shared/core/localization/**`, `app/composables/ui/useLocaleSuggestion/**`, `app/app.constants.ts` · Src: [19], [24], project: docs/architecture.md §4.7
- **[I18N-SERVER-LOCALE-FROM-COOKIE] The server derives the locale from the cookie** — The server resolves the request locale from the locale cookie, falling back to the configured default for a missing, unsupported or malformed value; every upstream call forwards an `Accept-Language` built from the same cookie and default locale, and the incoming request's `Accept-Language` is never forwarded.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/plugins/locale-detector/**`, `shared/utils/helpers/locale/**` · Src: [20], project: docs/architecture.md §4.7
- **[I18N-SSR-HYDRATION-SAME-LOCALE] SSR and hydration resolve the same locale** — For each cookie locale, the hydrated page shows no text swap and logs no hydration-mismatch warning, and no client code rewrites the locale during hydration.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [16], [23]
- **[I18N-LOCALE-DATA-REFETCHED] Locale-dependent data is refetched on switch** — Every locale-dependent fetch re-runs on locale change, including question themes, active questions and localized content and changelog queries, so no previous-locale data stays on screen.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/App.vue`, `app/pages/**/*.vue`, `app/components/domain/**/*.vue`, `app/stores/**` · Src: [34], project: docs/pwa.md
- **[I18N-LOCALE-IN-CACHE-KEYS] Data cache keys include the locale** — Every async-data or fetch key for locale-dependent data includes the locale, so SSR payloads and cached entries never serve another locale's content.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/pages/**/*.vue`, `app/components/**/*.vue`, `app/stores/**` · Src: [34]

## 8. Language switcher

- **[I18N-SWITCHER-ENDONYM-LABELS] Switcher labels are endonyms from configuration** — Switcher labels come from the locale configuration and are endonyms, never exonyms or bare ISO codes; custom locale properties such as the name are exposed at runtime (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/components/shared/core/localization/**` · Src: [1], [19], [24]
- **[I18N-SWITCHER-EVERY-LAYOUT] A switcher is reachable from every layout** — A locale switcher is reachable from every layout, game included, without starting or abandoning a game.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/layouts/**`, `app/pages/**/*.vue`, `app/components/domain/game/GameSidebar/**`, `app/components/domain/game/GameSettingsModal/**` · Src: [19]
- **[I18N-SWITCH-PRESERVES-STATE] Switching preserves route and game state** — Switching locale during a game keeps the user on the same route with the same question position and filters, then re-fetches the active questions in the new locale; switching on any other page stays on that page.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [23]
- **[I18N-SWITCH-FAILURE-HANDLED] Switch failure is handled** — If loading messages fails or the locale-setting call rejects, the previous locale stays usable and the stored cookie matches the displayed locale; the error is logged and surfaced through a translated error notification.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/shared/core/localization/**`, `app/composables/ui/useLocaleSuggestion/**` · Src: project: AGENTS.md

## 9. Message loading

- **[I18N-LAZY-PER-LOCALE-MESSAGES] Messages load lazily per locale** — Every locale loads its messages through the module's per-locale file list, with no inlined messages config and no message functions in locale files, so only the active locale's messages are fetched (verified: @nuxtjs/i18n 10.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/**` · Src: [18], [24]
- **[I18N-BUILT-MESSAGES-HASHED] Built message files are hashed and outside client chunks** — The built output keeps messages out of client chunks and only in content-hashed per-locale message files, so a translation fix is never masked by a stale immutable cache (verified: @nuxtjs/i18n 10.6).
  Evidence: `artifact` · Diff: ✗ · Severity: medium · Src: [18], [24]

## 10. Layout resilience

- **[I18N-CONTAINERS-SIZE-FROM-CONTENT] Translated containers size from content and never clip** — Buttons, tabs, badges, toasts and headers that hold translated labels have no fixed width or height and never clip their text unless the full text stays available through wrapping or a tooltip.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/config/**`, `app/**/*.constants.ts` · Src: [27], [5]
- **[I18N-TEXT-EXPANSION-TOLERATED] Text expansion is tolerated** — At 320 px and desktop widths, the longest-text locales render home, rules, the game action bar, sidebar, settings, filters and toasts without overflow, clipping or overlap, within the documented expansion budget.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [27], [5], project: docs/i18n.md
- **[I18N-FONT-COVERS-GLYPHS] The font covers every locale's glyphs** — The font-face character ranges cover every character used in the locale files and in the content, including accented letters, guillemets, the euro sign, ellipsis, the no-break space and the narrow no-break space; no fallback-font glyph appears mid-word.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/fonts.css`, `public/fonts/**`, `app/i18n/locales/**` · Src: [1]

## 11. Translation quality

- **[I18N-SOURCE-LOCALE-AUTHORED] The source locale is the only hand-authored locale** — Only the source locale's message and content files are authored by hand, and the other locales derive from it through the documented translation workflow; a diff that adds or rewords a key in a derived locale without the matching source-locale change is a finding.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/locales/fr/*.json`, `content/fr/**` · Src: [5], project: docs/i18n.md
- **[I18N-REGISTER-TERMS-CONSISTENT] Register and terminology are consistent per locale** — Each locale keeps one register and one canonical translation per game concept across UI, toasts, rules and changelog; a sample of the documented size per locale shows no mixed address form and no competing term.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [5], project: docs/i18n.md
- **[I18N-TRANSLATIONS-REVIEWED] Translations are reviewed before release** — Each target locale has a recorded review by a native or fluent speaker (who, when, which namespaces) for machine- or agent-generated translations; unreviewed machine translation shipped to the main branch is a finding.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [5]

## 12. Localized content

- **[I18N-CONTENT-TREE-PARITY] Content trees match across locales** — Every content file of the source locale exists at the same relative path in every other locale's content tree.
  Evidence: `command` · Diff: ✗ · Severity: high · Look: `content/**` · Src: [34]
- **[I18N-COLLECTION-PER-LOCALE] Each locale has its own content collection** — The content configuration defines a content collection and a changelog collection for every supported locale, each including only that locale's files, and pages query the collection of the active locale (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content.config.ts`, `app/pages/**/*.vue`, `app/components/domain/changelog/**` · Src: [34]
- **[I18N-CONTENT-FRONTMATTER-LOCALIZED] Content frontmatter is localized** — Every content file's frontmatter title and description are written in the file's locale, and changelog version and date match the source-locale file.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/**` · Src: [34], [17]
- **[I18N-CONTENT-FALLBACK-SAFETY-NET] Missing content falls back to the default locale** — When a locale's content entry is missing, the page falls back to the default-locale entry and never renders an empty page or a raw error.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/pages/**/*.vue` · Src: [34]
- **[I18N-MANIFEST-TEXTS-LOCALIZED] Manifest texts come from translations and are localized** — The web app manifest takes its name, description and shortcut labels from the default locale's translation files, never literals, sets its language, and exposes them localized for every supported locale or serves a per-locale manifest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/pwa/manifest/**`, `nuxt.config.ts` · Src: [30], project: docs/pwa.md §1
- **[I18N-OFFLINE-PAGE-LOCALIZED] Offline page copy is localized** — The offline page renders only offline-namespace keys and is prerendered in the build default locale, and the build-time and runtime default locales match.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/offline/**`, `app/i18n/locales/*/offline.json`, `nuxt.config.ts` · Src: project: docs/pwa.md §3
- **[I18N-ERROR-PAGES-LOCALIZED] Error pages are localized** — A 404 and a 500 response rendered with a non-default locale cookie show translated copy, never the framework's default English error page.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [15]

## 13. i18n testing

- **[I18N-PARITY-SPECS-DEEP] Parity specs cover every namespace and more than keys** — Every locale namespace has a translation spec that asserts, for all supported locales, placeholder multisets, plural branch counts, non-empty values and absence of untranslated source copies, not only equality of sorted key sets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/specs/*.translations.spec.ts` · Src: [7], [8], project: docs/unit-testing.md §6.11
- **[I18N-PARITY-SPECS-GATE-CI] Parity specs gate CI** — Translation specs run in a test project included in the CI unit-test run with no skipped or todo cases, so a new source-locale key without its translations fails the pipeline.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/vitest/**`, `app/i18n/specs/*.translations.spec.ts` · Src: [5], project: docs/unit-testing.md §6.11
- **[I18N-REFERENCED-KEYS-EXIST] Referenced keys exist in the source locale** — An automated check fails when code references a key absent from the source locale, through a static key scan or a missing-key handler that throws in tests; console warnings alone do not count as a gate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/vitest/**`, `tests/unit/setup/nuxt/use-i18n.nuxt.unit-setup.ts` · Src: [13]
- **[I18N-ACCEPTANCE-HTML-LANG] Acceptance covers html lang** — Acceptance scenarios assert `<html lang>` for the default locale, for a cookie-set locale and after a runtime switch.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/seo/seo-html-lang.feature` · Src: [29], [17]
- **[I18N-ACCEPTANCE-SWITCH-PERSIST] Acceptance covers switching and persistence** — An acceptance scenario switches locale, asserts that visible copy changes, reloads, and asserts the locale persisted through the cookie.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**/*.feature` · Src: [19]
- **[I18N-ACCEPTANCE-NO-AUTO-SWITCH] Acceptance covers no auto-switch on first visit** — An acceptance scenario with a supported non-default browser language and no cookie asserts that the page renders in the default locale and shows only the dismissible suggestion.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/locale-suggestion/*.feature` · Src: [16], [28]

## 14. Platinum aims

- **[I18N-AIM-PSEUDO-LOCALE-CHECK] Pseudo-localized layout check runs automatically** — An automated check renders the key pages with an expanded pseudo-localized locale and fails on overflow, clipping or overlap, so layout resilience to text expansion is verified on every change rather than by sampling.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `tests/acceptance/**`, `configs/**` · Src: [27], [5]
- **[I18N-AIM-PLURAL-CATEGORY-TESTS] Every plural category is exercised per locale** — The parity specs exercise every CLDR plural category of each locale with a representative count and assert the rendered form, not only the number of branches.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `app/i18n/specs/*.translations.spec.ts` · Src: [7], [8]

## Sources

[1] Internationalization Quick Tips for the Web (W3C) — https://www.w3.org/International/quicktips/ — fetched 2026-10-31 (stable tips page, no date shown)
[2] Declaring language in HTML (W3C i18n Q&A) — https://www.w3.org/International/questions/qa-html-language-declarations — fetched 2026-10-31 (no date shown)
[3] Structural markup and right-to-left text in HTML (W3C) — https://www.w3.org/International/questions/qa-html-dir — fetched 2026-10-31 (no date shown)
[5] Localization best practices for developers (Mozilla l10n) — https://mozilla-l10n.github.io/documentation/localization/dev_best_practices.html — fetched 2026-10-31 (main branch)
[6] Intl (MDN) — https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl — fetched 2026-10-31 (last modified 2025-09-24)
[7] Language Plural Rules (Unicode CLDR charts) — https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html — fetched 2026-10-31 (CLDR latest charts)
[8] Pluralization (Vue I18n docs source) — https://github.com/intlify/vue-i18n/blob/v11.4.8/docs/guide/essentials/pluralization.md — fetched 2026-10-31 (vue-i18n 11.4)
[9] Datetime Formatting (Vue I18n) — https://vue-i18n.intlify.dev/guide/essentials/datetime.html — fetched 2026-10-31 (Vue I18n v11 docs)
[10] Number Formatting (Vue I18n) — https://vue-i18n.intlify.dev/guide/essentials/number.html — fetched 2026-10-31 (Vue I18n v11 docs)
[11] Component Interpolation (Vue I18n) — https://vue-i18n.intlify.dev/guide/advanced/component.html — fetched 2026-10-31 (Vue I18n v11 docs)
[12] Message Format Syntax (Vue I18n docs source) — https://github.com/intlify/vue-i18n/blob/v11.4.8/docs/guide/essentials/syntax.md — fetched 2026-10-31 (vue-i18n 11.4; escape sequences from v11.3)
[13] Fallbacking (Vue I18n) — https://vue-i18n.intlify.dev/guide/essentials/fallback.html — fetched 2026-10-31 (Vue I18n docs)
[15] Installation (Nuxt I18n) — https://i18n.nuxtjs.org/docs/getting-started — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[16] Browser language detection (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/browser-language-detection — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[17] SEO (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/seo — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[18] Lazy-load translations (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/lazy-load-translations — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[19] Lang Switcher (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/lang-switcher — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[20] Server-Side Translations (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/server-side-translations — fetched 2026-10-31 (@nuxtjs/i18n 10.6, experimental)
[21] Locale fallback (Nuxt I18n) — https://i18n.nuxtjs.org/docs/guide/locale-fallback — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[22] Vue I18n Configuration (Nuxt I18n) — https://i18n.nuxtjs.org/docs/getting-started/vue-i18n — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[23] Usage (Nuxt I18n) — https://i18n.nuxtjs.org/docs/getting-started/usage — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[24] Options (Nuxt I18n docs source) — https://github.com/nuxt-modules/i18n/blob/v10.6.0/docs/content/docs/04.api/00.options.md — fetched 2026-10-31 (@nuxtjs/i18n 10.6)
[27] Text size in translation (W3C i18n) — https://www.w3.org/International/articles/article-text-size — fetched 2026-10-31 (no date shown)
[28] Accept-Language used for locale setting (W3C i18n Q&A) — https://www.w3.org/International/questions/qa-accept-lang-locales — fetched 2026-10-31 (no date shown)
[29] lang HTML global attribute (MDN) — https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/lang — fetched 2026-10-31 (last modified 2026-09-08)
[30] Web Application Manifest (W3C Working Draft) — https://www.w3.org/TR/appmanifest/ — fetched 2026-10-31 (WD 2026-10-26)
[31] Espace insécable (Wikipédia FR) — https://fr.wikipedia.org/wiki/Espace_ins%C3%A9cable — fetched 2026-10-31 (oldid 240875105)
[32] Punctuation and typography (Le Conjugueur, Le Figaro) — https://leconjugueur.lefigaro.fr/ukponctuationtypographie.php — fetched 2026-10-31 (no revision date)
[33] Intl.Collator (MDN) — https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/Collator — fetched 2026-10-31 (last modified 2025-07-10)
[34] Nuxt i18n module integration (Nuxt Content) — https://content.nuxt.com/docs/integrations/i18n — fetched 2026-10-31 (@nuxt/content 3.16)
[35] Internationalization (Nuxt UI) — https://ui.nuxt.com/docs/getting-started/integrations/i18n/nuxt — fetched 2026-10-31 (@nuxt/ui 4.12, automatic locale since 4.12)
