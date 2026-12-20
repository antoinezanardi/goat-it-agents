# SEO — SEO & social sharing

How search engines and social platforms discover, render, index and present the Goat It web game: environment indexability, robots signals, titles and descriptions, canonical URLs, locale-related SEO when locales share one URL, structured data, Open Graph and X cards, HTTP status codes, crawlability of server-rendered output, the production sitemap, page-experience signals, favicon and site identity, content signals, and search-operations tooling including the AI-crawler policy. The Nuxt SEO modules provide most of the mechanics, so checks verify the resulting signals rather than module internals.

The professional bar is a site where exactly the production host is indexable, every indexable page carries its own complete and consistent metadata in the initial server HTML, signals never contradict each other, and indexing health is monitored. The platinum aims at the end of the category raise the bar beyond conformance: a sitemap whose `lastmod` reflects real content changes and a clean indexing report on every indexable page.

**Decision doc:** `docs/seo.md` (section `## GOAT audit decisions`). **Not in this category:** Core Web Vitals, LCP/INP/CLS budgets and redirect-hop latency → PERF · `<html lang>`, translation parity of SEO texts and head metadata reactivity → I18N · web app manifest, `apple-touch-icon` and PWA icons → PWA · one `h1` per page, image `alt` text, link purpose and viewport zoom → A11Y · HTTP→HTTPS redirect and reverse-proxy host forwarding → PLAT · Host-header trust and error-response leakage → SEC · SEO acceptance-test coverage → TEST. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Indexing per environment](#1-indexing-per-environment)
- [2. Titles and descriptions](#2-titles-and-descriptions)
- [3. Canonical URLs](#3-canonical-urls)
- [4. Internationalized SEO under shared URLs](#4-internationalized-seo-under-shared-urls)
- [5. Structured data](#5-structured-data)
- [6. Social cards](#6-social-cards)
- [7. Status codes and errors](#7-status-codes-and-errors)
- [8. Rendering and crawlability](#8-rendering-and-crawlability)
- [9. Sitemap](#9-sitemap)
- [10. Page experience](#10-page-experience)
- [11. Favicon and site identity](#11-favicon-and-site-identity)
- [12. Content signals](#12-content-signals)
- [13. Search operations and AI-crawler policy](#13-search-operations-and-ai-crawler-policy)
- [14. Platinum aims](#14-platinum-aims)
- [Sources](#sources)

## 1. Indexing per environment

- **[SEO-SITE-ENV-DERIVED] Site environment derived from one variable** — The site environment derives from the documented environment variable when non-empty, otherwise is production only when the runtime mode is production; indexability is never set explicitly and the sitemap enablement derives from the same environment value, so one switch gates both (verified: nuxt-site-config 5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `shared/utils/helpers/site/**` · Src: [24], [51], project: docs/architecture.md §9.1
- **[SEO-ENV-BUILD-RUNTIME-MATCH] Same site environment at build and runtime** — The image build stage and the runtime stage carry the same site environment value, and each deploy passes the value of its own host, because the generated site config, sitemap enablement and static robots rules are serialized at build time.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile`, `.github/workflows/deploy-*.yml`, `.github/actions/docker-build/**` · Src: [41], project: docs/architecture.md §9.1
- **[SEO-ROBOTS-SIGNALS-ENABLED] Robots header and meta tag stay enabled** — Neither the robots header nor the robots meta tag is disabled, so every page carries both the `X-Robots-Tag` header and the robots meta tag (verified: @nuxtjs/robots 7.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [44], [7]
- **[SEO-STAGING-NOINDEX] Staging responses carry noindex** — On the staging host, every HTML 200 response for each documented indexable page carries `X-Robots-Tag: noindex, nofollow` and a matching robots meta tag in the server-rendered head (verified: @nuxtjs/robots 7.0).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [7], [41], [44], project: docs/seo.md
- **[SEO-STAGING-ROBOTS-BLOCKS-ALL] Staging robots.txt blocks all crawlers** — `GET /robots.txt` on the staging host answers `User-agent: *` with `Disallow: /`, `/sitemap.xml` answers 404 and `robots.txt` carries no `Sitemap:` line (verified: @nuxtjs/robots 7.0).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [41], [20], [8]
- **[SEO-PROD-ROBOTS-NOT-BLANKET] Production robots.txt is not a blanket block** — `GET /robots.txt` on the production host answers 200, UTF-8 and under 500 KiB, disallows neither everything for `User-agent: *` or Googlebot nor any asset needed for rendering, and carries an absolute `Sitemap:` line (verified: @nuxtjs/robots 7.0).
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [8], [36]
- **[SEO-PROD-PAGES-INDEXABLE] Production pages are indexable** — On the production host, each documented indexable page carries neither a `noindex` robots meta nor a `noindex` `X-Robots-Tag`, and its robots meta allows indexing with maximum snippet and image preview (verified: @nuxtjs/robots 7.0).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [37], [44], [2], project: docs/seo.md
- **[SEO-OFFLINE-FALLBACK-NOINDEX] Offline fallback is noindexed** — The prerendered offline fallback is excluded from robots indexing by a route rule, so it sends `X-Robots-Tag: noindex, nofollow` plus the robots meta and never appears in the sitemap (verified: @nuxtjs/robots 7.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [25], [42], project: docs/pwa.md §6
- **[SEO-DEINDEX-VIA-NOINDEX] Deindexing uses noindex, not Disallow** — A production URL that must leave the index is served with `noindex` and stays crawlable: no robots configuration or static robots file disallows it, because a crawler that obeys `robots.txt` never reads the `noindex` (verified: @nuxtjs/robots 7.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `public/**` · Src: [37], [41]

## 2. Titles and descriptions

- **[SEO-PAGE-OWN-TITLE-DESCRIPTION] Every indexable page sets its own title and description** — Each documented indexable page sets its title and description from its own localized SEO keys, so none relies on the SEO utilities' fallback title derived from the last URL slug (verified: nuxt-seo-utils 9.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/pages/**/*.vue`, `app/i18n/locales/*/seo.json` · Src: [11], [48], project: docs/seo.md
- **[SEO-SSR-TITLE-PAGE-SPECIFIC] Server-rendered title is non-empty and page-specific** — For each documented indexable page in each supported locale, the server-rendered `<title>` is non-empty, in the rendered locale, not the site name alone and not a bare separator.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [11], [23], project: docs/seo.md
- **[SEO-TEXTS-UNIQUE-PER-PAGE] Titles and descriptions are unique per page** — In every locale's SEO texts, page titles are pairwise distinct and share no boilerplate beyond the brand, and page descriptions are pairwise distinct, summarize their page in one or two sentences and are not site-wide boilerplate.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/i18n/locales/*/seo.json` · Src: [11], project: docs/seo.md
- **[SEO-SITE-NAME-ONCE] Site name appears exactly once** — Each page title contains the site name exactly once, whether appended by the title template or written in the title itself, and puts the page-specific term before the brand so mobile truncation keeps the distinguishing text (verified: nuxt-seo-utils 9.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/i18n/locales/*/seo.json` · Src: [11], [48]

## 3. Canonical URLs

- **[SEO-SITE-URL-ABSOLUTE-ORIGIN] Site URL is the absolute production origin** — The site URL resolves from its environment variable to an absolute `https://` origin without trailing path for each deployment, and the production deploy passes the production origin, so site config never falls back to the request URL at runtime (verified: nuxt-site-config 5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `envs/.env.example`, `.github/workflows/deploy-*.yml` · Src: [6], [51]
- **[SEO-CANONICAL-SELF-REFERENCING] Exactly one self-referencing canonical** — Every 200 HTML page contains exactly one `<link rel="canonical">` whose `href` is its own absolute URL built from the site URL and the current route, on the production host over `https://` and never the staging host, `http://`, `localhost` or an attacker-supplied `Host` (verified: nuxt-seo-utils 9.0).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [6], [47]
- **[SEO-CANONICAL-TRACKING-STRIPPED] Tracking parameters stripped from canonical** — A URL carrying tracking query parameters canonicalizes to the same URL without them, and only parameters that change page content stay in the canonical (verified: nuxt-seo-utils 9.0).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [47]
- **[SEO-PATH-VARIANTS-ONE-URL] Path variants resolve to one URL** — Trailing-slash and mixed-case variants of a page path either answer a single-hop 301/308 to the canonical path, a 404, or a 200 whose canonical is the canonical path; every permanent redirect answers 301/308 straight to the final canonical URL with no chain, and no canonical, sitemap `<loc>` or internal link targets a redirecting URL.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [30]
- **[SEO-CANONICAL-IGNORES-LOCALE-COOKIE] Canonical ignores the locale cookie** — The same path requested without a cookie and with each supported locale cookie value returns an identical canonical URL.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [6], project: docs/seo.md §1
- **[SEO-CANONICAL-SIGNALS-AGREE] Canonical signals agree** — For each indexable page, the HTML canonical, `og:url`, the JSON-LD `WebPage.url` and the sitemap `<loc>` are byte-identical absolute URLs (verified: nuxt-seo-utils 9.0).
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [6], [17]

## 4. Internationalized SEO under shared URLs

- **[SEO-LOCALE-STRATEGY-DOCUMENTED] Shared-URL locale strategy is the documented one** — The configured locale strategy, crawler locale and hreflang handling match the documented ones, and any change to them updates the decision doc in the same change.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `docs/seo.md` · Src: [4], [5], project: docs/seo.md §1
- **[SEO-NO-HREFLANG-WITHOUT-URLS] No hreflang alternates without distinct URLs** — While all locales share one URL per page, no `<link rel="alternate" hreflang>` and no `x-default` is emitted, the locale head helper is not used for alternates, and the sitemap emits no locale-prefixed entries and stays a single file (verified: @nuxtjs/sitemap 9.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/layouts/**`, `app/pages/**/*.vue` · Src: [4], [35], project: docs/seo.md §1
- **[SEO-NO-LANGUAGE-REDIRECT] No language-based redirect and crawlers get full HTML** — A request to an indexable page with a foreign `Accept-Language` and no cookie answers 200 in place with no 3xx and no JS redirect, and the same request with a Googlebot user agent returns the complete default-locale title, description and main content.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5], project: docs/seo.md §1
- **[SEO-OG-LOCALE-MATCHES-RENDERED] og:locale matches the rendered locale** — `og:locale` is in `language_TERRITORY` form and matches the rendered locale; the module only emits it when the locale carries a region code (verified: nuxt-seo-utils 9.0).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [17], [35], [47]

## 5. Structured data

- **[SEO-DEFAULT-SCHEMA-NODES-KEPT] Default WebSite and WebPage nodes kept** — The default `WebSite` and `WebPage` root nodes stay enabled and the application only extends them, and schema reactivity stays disabled, so JSON-LD is generated on the server for the request locale and is not expected to change after a client-side locale switch (verified: nuxt-schema-org 7.0).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `app/App.vue` · Src: [22], [50], project: docs/seo.md §3
- **[SEO-JSON-LD-PARSES] JSON-LD parses cleanly** — Every JSON-LD script on each indexable page is valid JSON with `@context` `https://schema.org`, and every `@graph` node has an explicit `@type` and `@id`.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [14]
- **[SEO-ORGANIZATION-IDENTITY-COMPLETE] Organization identity is complete** — The site identity declares an `Organization` with the documented name, `sameAs` including the project's GitHub URL, and a crawlable PNG `ImageObject` logo of at least 112×112 px with `width` and `height`.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `shared/constants/site.constants.ts` · Src: [15], project: docs/seo.md §3
- **[SEO-ONE-BRAND-NAME] One brand name everywhere** — `Organization.name`, `WebSite.name`, `og:site_name` and the web-app title meta all come from the same site-name constant, and the visible header and logo text name the same brand.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/App.vue`, `shared/constants/site.constants.ts` · Src: [15], [16]
- **[SEO-SINGLE-WEBSITE-NODE] Single WebSite node on the home page** — The server-rendered graph of the home page contains exactly one `WebSite` node, whose `name` and `url` equal the production origin, with site-name properties nested in that node rather than in a second `WebSite` block.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [16]
- **[SEO-MARKUP-VISIBLE-CONTENT-ONLY] Markup describes visible content only** — Every JSON-LD entity and property is backed by visible page content or real public facts, with no rating, review or offer data without real data behind it.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/App.vue`, `app/pages/**/*.vue`, `nuxt.config.ts` · Src: [14], [31]
- **[SEO-VALIDATORS-NO-ERRORS] Validators report no errors** — The home page passes Google's Rich Results Test and the Schema Markup Validator with zero errors, and the Search Console enhancement reports show no new invalid items.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [14], [39]

## 6. Social cards

- **[SEO-CORE-OG-TAGS-EVERY-PAGE] Core Open Graph tags on every page** — The server-rendered head of each indexable page contains `og:title`, `og:description`, `og:type` equal to `website`, `og:url` and `og:site_name`.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [17], [47]
- **[SEO-SOCIAL-TEXT-MIRRORS-METADATA] Social text mirrors the page metadata** — Each page sources its Open Graph title and description from the same localized SEO keys as its title and description.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**/*.vue` · Src: [17]
- **[SEO-OG-IMAGE-ABSOLUTE-HTTPS] og:image is an absolute HTTPS URL** — `og:image` and `twitter:image` resolve to an absolute `https://` URL on the production host or a CDN, never a relative path.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [17], [49]
- **[SEO-SOCIAL-IMAGE-PLATFORM-LIMITS] Social image file convention and platform limits** — The shared social image follows the SEO utilities' filename convention, so width, height and type tags are emitted, and an explicit image declaration also sets the dimensions; the file is at least 1200×630 close to 1.91:1 and at most 8 MB for Open Graph, and a 2:1 JPG, PNG, WEBP or GIF of at least 300×157, at most 4096×4096 and under 5 MB for X (verified: nuxt-seo-utils 9.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `public/og-image.png`, `app/pages/**/*.vue`, `app/App.vue` · Src: [49], project: docs/seo.md §2
- **[SEO-LARGE-X-CARD-REQUESTED] Large X card requested** — Every indexable page emits `<meta name="twitter:card" content="summary_large_image">`.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [19], [18]
- **[SEO-LOCALIZED-IMAGE-ALT] Localized og:image:alt and explicit twitter:image:alt** — The application sets the Open Graph image alt from a localized SEO key, describing the image rather than captioning the page, and declares the X image alt explicitly because X never infers it, within X's documented alt-text limit per locale.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/i18n/locales/*/seo.json` · Src: [17], [18], project: docs/seo.md §2

## 7. Status codes and errors

- **[SEO-UNKNOWN-ROUTE-REAL-404] Unknown routes answer a real 404, never a soft 404** — A request to a non-existent path answers HTTP 404 with the localized error page, never a 200 app shell, no 200 response renders empty or "page not found" content, and a missing resource raises a 404 error on the server.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [10], [3]
- **[SEO-ERROR-PAGES-NOINDEXED] Error pages are noindexed** — The HTML of a 404 and of a 500 response carries `noindex` through the robots meta or `X-Robots-Tag`.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [37]
- **[SEO-SERVER-FAILURES-5XX] Server failures surface as 5xx** — A failed server-side render answers 500, 502 or 503, never 200 with an error UI.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [10]

## 8. Rendering and crawlability

- **[SEO-INDEXABLE-ROUTES-SERVER-RENDERED] Indexable routes stay server-rendered** — Server rendering stays enabled for each documented indexable page, no route rule disables rendering or scripts for them, and hash routing is not enabled.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [3], project: docs/seo.md
- **[SEO-SSR-HTML-HAS-CONTENT] Server HTML contains the content** — With JavaScript disabled, each indexable page shows its main copy and navigation links in the server HTML, and primary content is visible without opening a tab, accordion or modal.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [3], [2]
- **[SEO-HEAD-METADATA-IN-INITIAL-HTML] Head metadata is in the initial HTML** — Title, description, canonical, Open Graph tags, robots meta and JSON-LD are present in the server response source, not only after hydration.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3]

## 9. Sitemap

- **[SEO-PROD-SITEMAP-VALID-XML] Production sitemap is valid XML** — On production, `GET /sitemap.xml` answers 200 with an XML content type and a UTF-8 `<urlset>` of absolute canonical URLs, within 50,000 URLs and 50 MB uncompressed.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [28], [9]
- **[SEO-SITEMAP-PRERENDERED-AT-BUILD] Sitemap is prerendered at build** — A production build contains the sitemap file in its public output, because the sitemap route is prerendered and generation never runs at runtime (verified: @nuxtjs/sitemap 9.1).
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [46], project: docs/architecture.md §9.1
- **[SEO-SITEMAP-INDEXABLE-ONLY] Only indexable pages listed** — The production sitemap lists each documented indexable page and excludes the offline fallback, error pages, API routes, build assets, noindexed routes and redirecting URLs.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [28], [21], project: docs/seo.md
- **[SEO-SITEMAP-LOC-ANSWERS-200] Every loc answers 200** — Each sitemap URL answers 200 on production with no 3xx, 4xx or 5xx.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [28], [10]
- **[SEO-LASTMOD-HONEST-OR-OMITTED] lastmod is honest or omitted** — Automatic `lastmod` stays disabled, no source sets `lastmod` to the build date, and `priority` and `changefreq` are not relied on (verified: @nuxtjs/sitemap 9.1).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `nuxt.config.ts` · Src: [28], [46]

## 10. Page experience

- **[SEO-MOBILE-DESKTOP-SAME-CONTENT] Mobile and desktop get the same content** — Requests with a mobile and a desktop user agent return the same title, description, canonical, structured data, main content and links, as indexing is mobile-first.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [29]
- **[SEO-NO-ENTRY-INTERSTITIAL] No intrusive interstitial on entry** — A first visit to an indexable page, including from search, shows no full-screen overlay covering the content, such as an auto-opened changelog modal; legally required notices are exempt.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [32]

## 11. Favicon and site identity

- **[SEO-FAVICON-CRAWLABLE-SQUARE] Favicon declared, crawlable and large enough** — The server-rendered head of the home page declares a `<link rel="icon">` whose URL answers 200, is not disallowed in `robots.txt`, stays stable across releases and is a square ICO, PNG or SVG of at least 48×48 px.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [13]

## 12. Content signals

- **[SEO-CRAWLABLE-PRODUCT-EXPLANATION] Crawlable content explains the product** — The server HTML of the home page contains crawlable text explaining the product's documented value proposition rather than only a logo and a play button, and each indexable page carries primary content matching its title with no near-duplicate pages competing for the same intent.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], project: docs/seo.md
- **[SEO-INDEXABLE-PAGES-LINKED-INTERNALLY] Indexable pages linked internally** — Each documented indexable page is reachable from the home page through crawlable `<a href>` links within one click, and each page links back to the home page.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**/*.vue`, `app/layouts/**`, `app/components/**/*.vue` · Src: [33], [1]

## 13. Search operations and AI-crawler policy

- **[SEO-SEARCH-CONSOLES-MONITORED] Search consoles verified and indexing monitored** — The production host is verified in Google Search Console with the sitemap submitted, verified in Bing Webmaster Tools with the sitemap submitted or IndexNow configured, and the Page Indexing and Sitemaps reports are reviewed after each release with no unexpected growth of Excluded, Soft 404 or Indexed-though-blocked.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [39], [29]
- **[SEO-AI-CRAWLER-POLICY-EXPLICIT] AI-crawler policy is explicit** — The AI-bot blocking option is set deliberately and the choice is recorded in the decision doc; blocking training tokens leaves AI search agents unblocked, and blocking `Google-Extended` also opts out of Gemini grounding (verified: @nuxtjs/robots 7.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `docs/seo.md` · Src: [43], [44], [27], [36], project: docs/seo.md

## 14. Platinum aims

- **[SEO-AIM-LASTMOD-REAL-CHANGES] Sitemap lastmod reflects real content changes** — Each sitemap `lastmod` equals the date of the last substantive change to that page's content and changes only when the content changes.
  Evidence: `artifact` · Diff: ✗ · Target: reach · Severity: low · Src: [28], [46]
- **[SEO-AIM-CLEAN-INDEX-COVERAGE] Every indexable page is indexed without exclusions** — The Page Indexing report shows each documented indexable page as indexed, with zero pages excluded, soft-404 or indexed-though-blocked, over the last full release cycle.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Src: [39], project: docs/seo.md

## Sources

[1] Search Engine Optimization (SEO) Starter Guide — https://developers.google.com/search/docs/fundamentals/seo-starter-guide — fetched 2026-10-31 (undated)
[2] Google Search technical requirements — https://developers.google.com/search/docs/essentials/technical — fetched 2026-10-31 (last updated 2025-12-18)
[3] Understand the JavaScript SEO basics — https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics — fetched 2026-10-31 (last updated 2026-03-04)
[4] Tell Google about localized versions of your page — https://developers.google.com/search/docs/specialty/international/localized-versions — fetched 2026-10-31 (undated)
[5] Managing multi-regional and multilingual sites — https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites — fetched 2026-10-31 (undated)
[6] How to specify a canonical with rel="canonical" and other methods — https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls — fetched 2026-10-31 (last updated 2026-07-10)
[7] Robots meta tag, data-nosnippet, and X-Robots-Tag specifications — https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag — fetched 2026-10-31 (undated)
[8] Robots.txt introduction and guide — https://developers.google.com/search/docs/crawling-indexing/robots/intro — fetched 2026-10-31 (last updated 2025-12-10)
[9] Learn about sitemaps — https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview — fetched 2026-10-31 (last updated 2025-12-10)
[10] How HTTP status codes affect Google's crawlers — https://developers.google.com/crawling/docs/troubleshooting/http-status-codes — fetched 2026-10-31 (last updated 2026-02-04)
[11] Influencing title links in Google Search — https://developers.google.com/search/docs/appearance/title-link — fetched 2026-10-31 (last updated 2025-12-10)
[13] Define a favicon to show in search results — https://developers.google.com/search/docs/appearance/favicon-in-search — fetched 2026-10-31 (last updated 2026-10-27)
[14] General structured data guidelines — https://developers.google.com/search/docs/appearance/structured-data/sd-policies — fetched 2026-10-31 (last updated 2026-07-10)
[15] Organization (Organization) structured data — https://developers.google.com/search/docs/appearance/structured-data/organization — fetched 2026-10-31 (last updated 2026-09-08)
[16] Site names in Google Search — https://developers.google.com/search/docs/appearance/site-names — fetched 2026-10-31 (undated)
[17] The Open Graph protocol — https://ogp.me/ — fetched 2026-10-31 (undated spec)
[18] Cards markup (X) — https://web.archive.org/web/20260116124848/https://developer.x.com/en/docs/x-for-websites/cards/overview/markup — fetched 2026-10-31 (archived 2026-01-16; original URL now 404/redirects)
[19] Summary Card with Large Image (X) — https://web.archive.org/web/20260112050218/https://developer.x.com/en/docs/x-for-websites/cards/overview/summary-card-with-large-image — fetched 2026-10-31 (archived 2026-01-12; original URL now 404/redirects)
[20] Nuxt Robots — https://nuxtseo.com/docs/robots/getting-started/introduction — fetched 2026-10-31 (library @nuxtjs/robots 7.0)
[21] Nuxt Sitemap — https://nuxtseo.com/docs/sitemap/getting-started/introduction — fetched 2026-10-31 (library @nuxtjs/sitemap 9.1)
[22] Nuxt Schema.org — https://nuxtseo.com/docs/schema-org/getting-started/introduction — fetched 2026-10-31 (last updated 2026-07-19, library nuxt-schema-org 7.0)
[23] Nuxt SEO Utils — https://nuxtseo.com/docs/seo-utils/getting-started/introduction — fetched 2026-10-31 (library nuxt-seo-utils 9.0)
[24] Nuxt Site Config — https://nuxtseo.com/docs/site-config/getting-started/introduction — fetched 2026-10-31 (library nuxt-site-config 5.0)
[25] Nuxt Robots: config using route rules — https://nuxtseo.com/docs/robots/guides/route-rules — fetched 2026-10-31 (library @nuxtjs/robots 7.0)
[27] Control web crawlers and crawl budget in Nuxt — https://nuxtseo.com/learn-seo/nuxt/controlling-crawlers — fetched 2026-10-31 (published 2024-11-03)
[28] Build and submit a sitemap — https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap — fetched 2026-10-31 (undated)
[29] Meta tags and attributes that Google supports — https://developers.google.com/search/docs/crawling-indexing/special-tags — fetched 2026-10-31 (undated)
[30] Redirects and Google Search — https://developers.google.com/search/docs/crawling-indexing/301-redirects — fetched 2026-10-31 (undated)
[31] Software app (SoftwareApplication) structured data — https://developers.google.com/search/docs/appearance/structured-data/software-app — fetched 2026-10-31 (undated)
[32] Avoid intrusive interstitials and dialogs — https://developers.google.com/search/docs/appearance/avoid-intrusive-interstitials — fetched 2026-10-31 (last updated 2025-12-10)
[33] SEO link best practices — https://developers.google.com/search/docs/crawling-indexing/links-crawlable — fetched 2026-10-31 (undated)
[35] Nuxt i18n: SEO — https://i18n.nuxtjs.org/docs/guide/seo — fetched 2026-10-31 (undated)
[36] How Google interprets the robots.txt specification — https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec — fetched 2026-10-31 (undated)
[37] Block Search indexing with noindex — https://developers.google.com/search/docs/crawling-indexing/block-indexing — fetched 2026-10-31 (last updated 2025-12-10)
[39] Get started with Search Console — https://developers.google.com/search/docs/monitor-debug/search-console-start — fetched 2026-10-31 (last updated 2025-12-10)
[41] Nuxt Robots: Disabling Site Indexing — https://nuxtseo.com/docs/robots/guides/disable-indexing — fetched 2026-10-31 (library @nuxtjs/robots 7.0)
[42] Nuxt Robots: Disable Page Indexing — https://nuxtseo.com/docs/robots/guides/disable-page-indexing — fetched 2026-10-31 (library @nuxtjs/robots 7.0)
[43] Nuxt Robots: Robots.txt Recipes — https://nuxtseo.com/docs/robots/guides/robot-recipes — fetched 2026-10-31 (library @nuxtjs/robots 7.0)
[44] Nuxt Robots: Nuxt Config — https://nuxtseo.com/docs/robots/api/config — fetched 2026-10-31 (library @nuxtjs/robots 7.0)
[46] Nuxt Sitemap: Config — https://nuxtseo.com/docs/sitemap/api/config — fetched 2026-10-31 (library @nuxtjs/sitemap 9.1)
[47] Nuxt SEO Utils: Best Practice Default Meta — https://nuxtseo.com/docs/seo-utils/guides/default-meta — fetched 2026-10-31 (library nuxt-seo-utils 9.0)
[48] Nuxt SEO Utils: Enhanced Titles — https://nuxtseo.com/docs/seo-utils/guides/fallback-title — fetched 2026-10-31 (library nuxt-seo-utils 9.0)
[49] Nuxt SEO Utils: Open Graph Images — https://nuxtseo.com/docs/seo-utils/guides/open-graph-images — fetched 2026-10-31 (library nuxt-seo-utils 9.0)
[50] Nuxt Schema.org: Default Schema.org — https://nuxtseo.com/docs/schema-org/guides/default-schema-org — fetched 2026-10-31 (library nuxt-schema-org 7.0)
[51] Nuxt Site Config: How it works — https://nuxtseo.com/docs/site-config/guides/how-it-works — fetched 2026-10-31 (library nuxt-site-config 5.0)
