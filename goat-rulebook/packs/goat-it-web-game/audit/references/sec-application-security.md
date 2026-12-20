# SEC — Application security

Security of the running Goat It web game: HTTP response headers and browser isolation, the nonce-based Content Security Policy, XSS and injection risks in Vue/Nuxt rendering, validation of every input reaching the server proxy, the outbound pipeline to the Goat It API, secret and configuration exposure in the client bundle and the production output, abuse and cost amplification (rate limiting, client-IP trust, fan-out, ReDoS), cookie flags and client storage, error leakage, security event logging, vulnerability disclosure, third-party resources and remaining web risks (CORS, open redirect, CSRF, Host header, prototype pollution).

The professional bar is a browser-facing product that enforces its security decisions at runtime, leaks nothing to clients, and whose documented policy matches what the production build actually sends. The platinum aims at the end of the category raise the bar beyond conformance: externally graded headers, HSTS preload and DOM-sink enforcement through Trusted Types.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Not in this category:** dependency vulnerabilities, package manager, Renovate and `.env*` in git → SUP · workflows → CICD · image and build secrets → PLAT · Sentry data collection, cookie consent → PRIV · timeouts, retries, cancellation → REL · alerting, log shipping, structured log schema → OPS · Cache Storage and runtime caching scope → PWA. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Headers and browser isolation](#1-headers-and-browser-isolation)
- [2. Content Security Policy](#2-content-security-policy)
- [3. XSS and injection in Vue and Nuxt](#3-xss-and-injection-in-vue-and-nuxt)
- [4. Server input validation and API contract](#4-server-input-validation-and-api-contract)
- [5. Outbound calls, SSRF and upstream pipeline](#5-outbound-calls-ssrf-and-upstream-pipeline)
- [6. Secrets and configuration exposure](#6-secrets-and-configuration-exposure)
- [7. Abuse, DoS and cost amplification](#7-abuse-dos-and-cost-amplification)
- [8. Cookies and client storage](#8-cookies-and-client-storage)
- [9. Error handling and information leakage](#9-error-handling-and-information-leakage)
- [10. Security logging](#10-security-logging)
- [11. Vulnerability disclosure](#11-vulnerability-disclosure)
- [12. Third-party resources](#12-third-party-resources)
- [13. Other web risks](#13-other-web-risks)
- [14. Platinum aims](#14-platinum-aims)
- [Sources](#sources)

## 1. Headers and browser isolation

- **[SEC-HEADERS-SET-ON-EVERY-RESPONSE] Security headers on every response** — On the production build, every HTML route, API route, static asset, health probe and unknown path returns each documented security response header with its documented value.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Look: `server/middleware/**`, `tests/acceptance/features/security/**` · Src: [8], [30], project: docs/security.md
- **[SEC-HSTS-MAX-AGE-MINIMUM] HSTS max-age minimum** — `Strict-Transport-Security` carries `max-age` of at least `31536000`; `includeSubDomains` and `preload` are present only once every subdomain is HTTPS-only and the domain is submitted to the preload list, otherwise their omission is documented.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**` · Src: [8], [4], project: docs/security.md
- **[SEC-NOSNIFF-ON-EVERY-RESPONSE] nosniff on every response** — Every response, including JSON and error responses, carries `X-Content-Type-Options: nosniff` and an explicit `Content-Type` matching its body.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/utils/security/**` · Src: [8], [19]
- **[SEC-REFERRER-POLICY-STRICT] Strict Referrer-Policy** — `Referrer-Policy` is `strict-origin-when-cross-origin` or stricter (`same-origin`, `no-referrer`), so outbound links never receive in-app paths or query strings.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/utils/security/**` · Src: [8], [4]
- **[SEC-LEGACY-FRAMING-FALLBACK] Legacy framing fallback** — Responses send `X-Frame-Options: DENY` alongside the CSP `frame-ancestors 'none'` directive for browsers without CSP Level 2; `SAMEORIGIN` and `ALLOW-FROM` values are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**` · Src: [8], [4]
- **[SEC-PERMISSIONS-POLICY-DENY-UNUSED] Permissions-Policy denies unused features** — `Permissions-Policy` disables every powerful browser feature the product does not use (at least camera, microphone, geolocation, display capture, payment and USB), and grants no feature to `*`.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/utils/security/**` · Src: [8], [13]
- **[SEC-CROSS-ORIGIN-ISOLATION-POLICIES] Cross-origin isolation policies** — Documents send `Cross-Origin-Opener-Policy: same-origin` and responses send `Cross-Origin-Resource-Policy: same-origin` or `same-site`; `Cross-Origin-Embedder-Policy` appears only when a documented feature requires cross-origin isolation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**`, `server/middleware/**` · Src: [8], [19], [4]

## 2. Content Security Policy

- **[SEC-CSP-SCRIPT-SRC-NONCE] Nonce-based script-src** — `script-src` is `'self'` plus a per-render nonce (optionally `'strict-dynamic'`), with no `'unsafe-inline'`, no `*`, `https:`, `http:` or `data:` source and no third-party host; eval-class allowances are covered by the no-eval-allowances check.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/security/**` · Src: [9], [20], [4], project: docs/security.md
- **[SEC-CSP-NONCE-ON-EVERY-SCRIPT] Nonce on every rendered script** — On every HTML route of the production build, including the 404 page, each `<script>` element of the rendered document carries the nonce of the response CSP header and the browser reports zero CSP violations.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Look: `tests/acceptance/features/security/**` · Src: [20], [9], project: docs/security.md
- **[SEC-CSP-BASELINE-DIRECTIVES] CSP baseline directives** — The enforced policy contains `default-src 'self'`, `object-src 'none'`, `base-uri 'self'` or `'none'`, `form-action 'self'` and `frame-ancestors 'none'`, and is delivered as an HTTP header, never only through `<meta http-equiv>`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/security/**` · Src: [9], [4], [19]
- **[SEC-CSP-VIOLATION-REPORTING] CSP violation reporting** — When violation reporting is configured, the policy declares a `report-to` group with a matching `Reporting-Endpoints` header targeting a same-origin endpoint that accepts `application/reports+json`, answers `204`, is rate limited and logs reports in a bounded form; without configured reporting the check is N/A.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/utils/security/**`, `server/routes/**` · Src: [9], [4], [7]
- **[SEC-CSP-ENFORCED-ON-HTML] Enforced CSP on every HTML response** — Every HTML response of the production build, including 404 and 500 error pages, carries `Content-Security-Policy`, not only `Content-Security-Policy-Report-Only`.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Look: `tests/acceptance/features/security/**` · Src: [8], [9], [4]
- **[SEC-CSP-ENFORCE-MODE-DEPLOYED] Enforce mode in deployed environments** — The CSP is enforced in every deployed environment; report-only mode is limited to non-deployed environments, the disabled mode is never deployed and any mode switch accepts only the documented modes.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `envs/**`, `server/utils/env/**`, `nuxt.config.ts` · Src: [9], project: docs/security.md
- **[SEC-CSP-NONCE-ENTROPY] Nonce entropy** — The nonce is generated per render by a cryptographically secure random generator with at least 128 bits of entropy, base64-encoded, and is never derived from time, a counter or request data.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**` · Src: [9], [20]
- **[SEC-CSP-NONCE-FRESHNESS] Nonce freshness** — Two consecutive requests to the same server-rendered route return different nonces in both header and HTML, and no cache or revalidation rule serves HTML whose nonce was minted for an earlier response.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [9], [20]
- **[SEC-CSP-NO-PRERENDERED-NONCE] No nonce baked into prerendered pages** — Every prerendered route renders without scripts or is covered by a hash-based policy, so no nonce is frozen at build time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [9], [20]
- **[SEC-CSP-NONCE-STAMPING-SCOPE] Nonce stamping scope** — The nonce is attached only to framework-emitted script markup; application-rendered body HTML is never rewritten, so an injected `<script>` cannot inherit the nonce.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/security/**`, `server/plugins/csp-nonce/**` · Src: [9], project: docs/security.md
- **[SEC-CSP-NO-EVAL-ALLOWANCES] No eval-class allowances** — `'unsafe-eval'` is absent from `script-src`; `'wasm-unsafe-eval'` is present only while a documented client-side WebAssembly feature requires it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/security/**` · Src: [9], [2], project: docs/security.md
- **[SEC-CSP-NO-RUNTIME-PARSER-COMPILATION] No runtime parser compilation in client code** — Client code never builds schema parsers at runtime through dynamic code generation, which a CSP without eval-class allowances blocks (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `shared/**/*.ts` · Src: [26], [9]
- **[SEC-CSP-STYLE-SRC-SCOPE] style-src scope** — `style-src` is `'self'` plus `'unsafe-inline'` only with its documented reason; no style nonce or hash is mixed in (it would cancel `'unsafe-inline'`) and no third-party style host is listed.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/utils/security/**` · Src: [9], project: docs/security.md
- **[SEC-CSP-MINIMAL-FETCH-DIRECTIVES] Minimal fetch directives** — `connect-src` is `'self'` plus only the exact error-monitoring ingest origin derived from a valid DSN (never a wildcard host, `https:` or `*`), and every other fetch directive lists only the documented origins in use, with no wildcard, scheme-only or undocumented third-party source.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**`, `shared/utils/helpers/sentry/**` · Src: [9], [19], project: docs/security.md

## 3. XSS and injection in Vue and Nuxt

- **[SEC-XSS-NO-VHTML-UNTRUSTED] No raw HTML rendering of untrusted data** — No raw-HTML rendering directive or HTML property binding receives an untrusted value (upstream API data, route or query values, cookie or storage values, parameterised locale messages, content data); any remaining use renders a compile-time constant or server-sanitized HTML (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [21], [10], [2]
- **[SEC-XSS-NO-DANGEROUS-DOM-SINKS] No dangerous DOM sinks** — `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `srcdoc` and `Range.createContextualFragment` are absent from client and shared code, or receive only constants.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.ts`, `app/**/*.vue`, `shared/**/*.ts` · Src: [10], [2], [21]
- **[SEC-XSS-URL-SCHEME-ALLOWLIST] URL-scheme allowlist for bound URLs** — Every data-driven URL bound to a navigation or resource attribute is validated against an explicit scheme allowlist before render, because generic URL validators accept `javascript:` and `data:` schemes (verified: zod 4.6) and Vue does not sanitize URL schemes (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `shared/schemas/**`, `shared/utils/helpers/question/**`, `app/**/*.vue` · Src: [25], [21], [2], [10]
- **[SEC-XSS-SAFE-EXTERNAL-LINKS] Safe external links** — Every link opening a new browsing context renders a `rel` containing `noopener`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue` · Src: [21]
- **[SEC-XSS-CONSTRAINED-STYLE-BINDINGS] Constrained style bindings** — Style bindings use fixed property names; no API or user string is bound as a whole CSS declaration or rendered inside a style element (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue` · Src: [21]
- **[SEC-XSS-PLAIN-TEXT-LOCALE-MESSAGES] Plain-text locale messages** — Locale message values contain no HTML markup, no translated message is rendered as raw HTML, and message keys are never built from API or user input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/locales/**`, `app/**/*.vue` · Src: [2], [10]
- **[SEC-XSS-TRUSTED-MARKDOWN-SOURCES] Trusted markdown sources only** — Content collections load only repository-owned files (no remote source, no user-authored markdown); any other source adds an HTML sanitizer, because the content pipeline ships no built-in sanitizer (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `content.config.ts`, `nuxt.config.ts`, `content/**` · Src: [27], [2], [10]
- **[SEC-XSS-SSR-PAYLOAD-ESCAPING] SSR payload escaping** — With a stubbed upstream returning question text containing script-closing sequences, HTML comment openers and U+2028/U+2029, the rendered HTML and the hydration payload keep the text escaped: no markup breakout and no script execution.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [2], [4]
- **[SEC-XSS-NO-RUNTIME-TEMPLATE-COMPILATION] No runtime template compilation** — No runtime template compilation occurs: no template is built from data, the template compiler is not bundled into the client, no dynamic component is fed an API or user string, and Vue is never mounted on server-rendered user content (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/**/*.ts`, `nuxt.config.ts` · Src: [21]
- **[SEC-XSS-NO-STRING-EVALUATED-CODE] No string-evaluated code** — `eval`, `new Function`, string-form timers and data bound to inline event-handler attributes are absent from client, server and shared code.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.ts`, `server/**`, `shared/**/*.ts` · Src: [12], [2], [21], [32]

## 4. Server input validation and API contract

- **[SEC-INPUT-SCHEMA-VALIDATED-HANDLERS] Schema-validated handler inputs** — Every API handler validates its query, body and path parameters against a schema before use; no raw query, body or route-parameter value reaches the upstream call (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/api/**`, `server/utils/goat-it-api/**` · Src: [3], [13], [12], [23]
- **[SEC-INPUT-UNKNOWN-KEY-POLICY] Explicit unknown-key policy** — Each request schema, including schemas imported from shared packages, sets its unknown-key policy deliberately to reject or strip, and no schema forwards unknown keys upstream (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/api/**`, `shared/schemas/**` · Src: [25], [3]
- **[SEC-INPUT-BODY-SIZE-GUARD] Request body-size guard** — Every body-bearing API request is rejected before its body is buffered when its declared length is missing, invalid or above the documented limit, because the framework's body readers buffer the whole body and expose no size-limit option (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/middleware/**`, `server/utils/security/**` · Src: [23], [12], [16], [31], project: docs/security.md
- **[SEC-INPUT-JSON-ONLY-BODIES] JSON-only request bodies** — Body-bearing API routes accept only `application/json` and answer `415` otherwise, because the body reader also parses `application/x-www-form-urlencoded` (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/utils/security/**` · Src: [23], [13]
- **[SEC-INPUT-REPEATED-QUERY-REJECTED] Repeated query parameters rejected** — A repeated scalar query parameter fails validation with `400` instead of reaching the upstream as an unexpected array type (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/api/**` · Src: [23], [3]
- **[SEC-INPUT-COLLECTION-BOUNDS] Numeric and collection bounds** — Every numeric limit input is clamped to the documented maximum, and every array and string input declares an explicit maximum length in its schema.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/api/**`, `server/utils/goat-it-api/**`, `shared/constants/**` · Src: [3], [12], project: docs/security.md
- **[SEC-INPUT-VALIDATION-FAILURE-400] Validation failures answer 400** — Schema failures answer `400` with a fixed status message and the documented invalid-request error code, without validator issue text or echoed input, and never fall through to `500`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [12], [15], project: docs/security.md
- **[SEC-INPUT-METHOD-ALLOWLIST] Method allowlist** — Every API and server route accepts only explicitly declared HTTP methods; no method-less or catch-all handler accepts arbitrary verbs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/api/**`, `server/routes/**` · Src: [13], [5]
- **[SEC-INPUT-API-RESPONSES-UNCACHEABLE] Private, uncacheable API responses** — Every API response carries `Cache-Control: private, no-store` and a `Vary` header covering every request input that changes the response, such as the locale cookie.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/utils/security/**` · Src: [8], [13], project: docs/security.md

## 5. Outbound calls, SSRF and upstream pipeline

- **[SEC-OUTBOUND-VALIDATED-BASE-URL] Validated upstream base URL** — The upstream base URL is required, parsed as an absolute URL and `https:` in production (loopback and internal hosts exempt), and an invalid value aborts server boot.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/env/**`, `server/plugins/env-validation/**` · Src: [11], [3], [6], project: docs/security.md
- **[SEC-OUTBOUND-FIXED-DESTINATION] Fixed upstream destination** — Server code issues outbound requests only against the configured upstream base URL; no handler fetches a URL, host, port or scheme derived from request data (no image proxy, link preview or webhook).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `server/api/**`, `server/utils/goat-it-api/**` · Src: [11], [6]
- **[SEC-OUTBOUND-ENCODED-PATH-SEGMENTS] Encoded upstream path segments** — Upstream paths are built from constants with every segment percent-encoded and no request value concatenated into the path, so `..`, `%2e%2e` and `//` cannot escape the API prefix.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [11], [2], project: docs/security.md
- **[SEC-OUTBOUND-REDIRECTS-REFUSED] Upstream redirects refused** — Upstream calls refuse redirects, so the API-key header never follows a cross-origin redirect.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [11], project: docs/security.md
- **[SEC-OUTBOUND-HEADER-ALLOWLIST] Outbound header allowlist** — The upstream request carries only the documented allowlisted headers (the API key and a validated `Accept-Language`); client `Cookie`, `Authorization`, `Host` and `X-Forwarded-*` headers are never forwarded wholesale.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [11], [14]
- **[SEC-OUTBOUND-FAILURES-NOT-REFLECTED] Upstream failures not reflected** — Upstream status text, body, headers and messages are never forwarded verbatim; upstream authentication failures become a generic gateway error without detail, and only a schema-validated upstream error code (plus `Retry-After` on `429`) passes through.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [15], [14], project: docs/security.md
- **[SEC-OUTBOUND-RESPONSES-VALIDATED] Upstream responses validated** — Every upstream payload is parsed with its schema before mapping; only unrecognized-key drift is stripped, and any other mismatch becomes the documented gateway error.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**`, `server/api/**` · Src: [3], [13], project: docs/security.md
- **[SEC-OUTBOUND-RESPONSE-SIZE-CAPPED] Upstream response size capped** — The upstream response body is size-capped before parsing, or the uncapped size is documented as a known limitation with its compensating controls.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**` · Src: [11], [12], project: docs/security.md

## 6. Secrets and configuration exposure

- **[SEC-SECRETS-SERVER-ONLY-CONFIG] Server-only secrets in private configuration** — Every secret and upstream connection value lives in private runtime configuration; the public runtime configuration holds only non-secret values, and no secret is read from a public-prefixed variable or a client-imported constant.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `nuxt.config.ts`, `server/utils/runtime-config/**`, `envs/**` · Src: [14], [6], project: docs/security.md
- **[SEC-SECRETS-ABSENT-FROM-CLIENT-ARTIFACT] No secret in the client artifact** — After a production build, searching the public output, rendered HTML and payloads for the secret values and secret header or variable names returns zero hits.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [14], [6]
- **[SEC-SECRETS-SOURCE-MAPS-CONFIG] Source maps not published by configuration** — Production keeps client source maps disabled, or generates hidden source maps that the source-map upload configuration deletes after upload (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [28], [6]
- **[SEC-SECRETS-NO-PUBLIC-SOURCE-MAPS] No source map in the public output** — The built public output contains no source map file and no JavaScript chunk ends with a `sourceMappingURL` comment.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [28], [6]
- **[SEC-SECRETS-ENV-VALIDATION-NO-ECHO] Env validation never echoes values** — Missing or invalid environment values abort server boot with messages naming the variable only, never its value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/env/**`, `server/plugins/env-validation/**` · Src: [14], [7], project: docs/security.md
- **[SEC-SECRETS-PAYLOAD-FREE-SERVER-DATA] Payload free of server-only data** — The SSR payload and shared state values contain no private runtime configuration, upstream URL, request headers or raw upstream error bodies.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [14], [6]

## 7. Abuse, DoS and cost amplification

- **[SEC-ABUSE-API-RATE-LIMITER] API rate limiter** — Every public API route is rate limited with an explicit window and budget drawn from validated configuration within the documented limits.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/middleware/**`, `server/utils/rate-limit/**` · Src: [12], [16], [13], project: docs/security.md
- **[SEC-ABUSE-CLIENT-IP-TRUST-MODEL] Client IP trust model** — Proxy trust defaults to off; when enabled, the client key is read from the forwarded header only behind a proxy that controls it, through the framework's documented safe accessor, and a request whose client IP cannot be resolved is limited under a shared fallback key or its exemption is documented with a compensating control (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/rate-limit/**` · Src: [23], [12], [5], project: docs/security.md
- **[SEC-ABUSE-PROXY-OVERWRITES-FORWARDED-FOR] Reverse proxy overwrites forwarded client IP** — Whenever production enables proxy trust, the maintainer confirms the reverse proxy overwrites the client-supplied `X-Forwarded-For` header instead of appending to it.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [12], project: docs/security.md
- **[SEC-ABUSE-RATE-LIMIT-429-CONTRACT] 429 contract** — Throttled responses answer `429` with `Retry-After` in seconds and the documented rate-limited error code.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/middleware/**` · Src: [16], [13], project: docs/security.md
- **[SEC-ABUSE-LIMITER-STATE-SCOPE] Limiter state scope documented** — The documentation states whether the limiter state is per instance, and any multi-replica deployment uses a shared store.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/rate-limit/**` · Src: [16], project: docs/security.md
- **[SEC-ABUSE-NO-UPSTREAM-FAN-OUT] No upstream fan-out** — One client request triggers at most one upstream call plus the documented bounded retries, non-idempotent calls are never multiplied, and no handler loops over a client-supplied array issuing upstream requests.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/api/**`, `server/utils/goat-it-api/**` · Src: [16], [6], project: docs/security.md
- **[SEC-ABUSE-REDOS-SAFE-PATTERNS] ReDoS-safe patterns** — Regular expressions applied to request headers, query values, cookies or upstream strings contain no nested or overlapping quantifiers and run on length-bounded input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/**`, `shared/utils/**` · Src: [12], [16]
- **[SEC-ABUSE-EDGE-SLOW-REQUEST-PROTECTION] Slow-request protection at the edge** — The maintainer confirms the production reverse proxy enforces the documented header, body, send and keep-alive timeouts and a request-rate limit in front of the application server (configuration lives outside the repository).
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [16], project: docs/security.md

## 8. Cookies and client storage

- **[SEC-COOKIES-EXPLICIT-SAMESITE] Explicit SameSite** — Every cookie sets `sameSite` to `lax` or `strict` explicitly, through shared defaults or per-cookie options; `none` appears only with `secure` and a written reason.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/constants/**`, `shared/enums/**`, `app/composables/**` · Src: [17], [4]
- **[SEC-COOKIES-SECURE-FLAG] Secure flag** — Every cookie is set with `secure: true` in production.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/constants/**`, `app/composables/**` · Src: [17], [4]
- **[SEC-COOKIES-LEAST-PRIVILEGE-SCOPE] Least-privilege cookie scope** — Cookies set no `domain` attribute (host-only) and a `path` of `/` or narrower, and any cookie that client code never reads is `httpOnly`, with client-read preference cookies as the documented exception.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `shared/constants/**`, `app/composables/**` · Src: [17], [4]
- **[SEC-COOKIES-VALUES-VALIDATED-ON-READ] Cookie values validated on read** — Every cookie value is treated as untrusted input: enumerated values are checked against their allowed set before use or forwarding, and structured cookies are parsed with a schema and fall back to defaults on failure.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**`, `server/utils/goat-it-api/**`, `server/plugins/locale-detector/**` · Src: [3], [17]
- **[SEC-COOKIES-NO-SECRETS-IN-CLIENT-STORAGE] No secrets in client storage** — Local storage, session storage, IndexedDB and cookies hold no token, API key or personal data, and every key written is enumerable from source.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.ts` · Src: [17], [10]

## 9. Error handling and information leakage

- **[SEC-ERRORS-CLIENT-VISIBLE-FIELDS-SAFE] Client-visible error fields are safe** — Server-created errors put only fixed, client-safe text in the fields that reach the client, keep diagnostics in fields not propagated to the client, and never pass upstream or user text to the status message or status line (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/**` · Src: [24], [15], [7]
- **[SEC-ERRORS-GENERIC-UNEXPECTED-RESPONSE] Generic unexpected-error response** — Non-HTTP errors in API handlers become `500` with the documented internal-error code, and no raw `Error` escapes with its message (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [24], [15], project: docs/security.md
- **[SEC-ERRORS-PRODUCTION-RESPONSES-NO-LEAK] Production error responses leak nothing** — Forced 404 and 500 responses on an HTML route and on an API route of the production build contain no stack trace, file path, framework or version, environment name or upstream body.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Look: `tests/acceptance/features/security/**` · Src: [15], [7]
- **[SEC-ERRORS-MINIMAL-HEALTH-PROBES] Minimal health probes** — Liveness and readiness probes return only a status and a readiness result, with no upstream URL, error message, dependency version or environment name.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/routes/**`, `server/utils/goat-it-api/**` · Src: [6], [15]
- **[SEC-ERRORS-NO-DEV-ROUTES-PRODUCTION] No dev or test routes in production** — The built server output exposes no devtools endpoint, playground, test, seed, reset or debug handler; its routes are limited to the documented API, health, page and static-asset routes.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [6], [1], project: docs/security.md

## 10. Security logging

- **[SEC-LOGGING-SECURITY-EVENTS-EMITTED] Security events logged** — Rate-limit rejections, body-guard rejections, validation failures, upstream authentication failures, refused redirects and schema drift each emit a named server log event (aggregated or sampled when noisy).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/middleware/**`, `server/utils/goat-it-api/**` · Src: [7], [33], [16]
- **[SEC-LOGGING-FIELD-ALLOWLIST] Logged-field allowlist** — Server logs carry only the documented allowlisted fields (event name, status, method, query-free path, format-checked error class and code) and never request or response bodies, cookies, authorization headers, query strings, API or game keys, error data payloads or source IPs.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/logging/**`, `server/plugins/error-logging/**` · Src: [7], [14], project: docs/security.md
- **[SEC-LOGGING-REDACTION-DEFENSE-IN-DEPTH] Redaction as defense in depth** — The logger redaction paths cover every documented sensitive field name, including the upstream key header, at top level and under request and header objects.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**` · Src: [14], [7], project: docs/security.md
- **[SEC-LOGGING-INJECTION-SAFE] Log-injection safe** — User and upstream values are logged as structured fields, never concatenated into message strings, and free-text fields pass a format check so CR/LF cannot forge log entries.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/utils/goat-it-api/**` · Src: [7]

## 11. Vulnerability disclosure

- **[SEC-DISCLOSURE-SECURITY-POLICY-FILE] Security policy file** — A `SECURITY.md` at the repository root or in `.github/` names the supported versions, a private reporting channel and the expected response time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [22], [29]
- **[SEC-DISCLOSURE-PRIVATE-REPORTING-ENABLED] Private vulnerability reporting enabled** — Private vulnerability reporting is enabled for the repository, or the security policy names another private channel.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: [29]
- **[SEC-DISCLOSURE-SECURITY-TXT-VALID] security.txt served and valid** — `/.well-known/security.txt` on the production host returns `200` with `Content-Type: text/plain; charset=utf-8` over HTTPS (not the HTML catch-all or 404 page); the file has at least one `Contact:` URI matching the security policy, exactly one future `Expires:` in RFC 3339 under one year ahead, and a `Canonical:` equal to its retrieval URI.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [22]

## 12. Third-party resources

- **[SEC-THIRD-PARTY-ORIGIN-INVENTORY] Third-party origin inventory** — Every third-party origin the browser contacts is documented in the security decision doc and matches both the CSP and the rendered HTML; fonts, images and scripts are self-hosted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/security.md`, `nuxt.config.ts`, `public/**` · Src: [4], [9], project: docs/security.md
- **[SEC-THIRD-PARTY-SRI-EXTERNAL-ASSETS] SRI on external assets** — Every externally hosted script or stylesheet carries an `integrity` attribute with a SHA-384 or stronger digest, a `crossorigin` attribute and a version-pinned URL.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `app/**/*.vue` · Src: [4], [9]
- **[SEC-THIRD-PARTY-SDK-BUNDLED-FIRST-PARTY] Monitoring SDK bundled first-party** — The browser monitoring SDK is bundled from the package registry, not loaded from a CDN loader snippet or an inline script without a nonce, and it sends events only to the DSN-derived ingest origin.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**` · Src: [9], [20], project: docs/security.md

## 13. Other web risks

- **[SEC-WEB-NO-OPEN-REDIRECT] No open redirect** — No query or cookie value reaches a redirect or navigation sink without a same-origin allowlist, and external navigation receives constants only.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**` · Src: [4]
- **[SEC-WEB-NO-CORS-HEADERS] No CORS headers** — The same-origin app emits no `Access-Control-Allow-*` header, never reflects `Origin` and never sends `Access-Control-Allow-Credentials: true`.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `server/**` · Src: [13], [4]
- **[SEC-WEB-CSRF-POSTURE] CSRF posture** — State-changing endpoints require a non-CORS-safelisted content type and no cookie is the sole authorization for a write (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/api/**` · Src: [13], [4], [23]
- **[SEC-WEB-HOST-HEADER-TRUST] Host and forwarded-header trust** — Canonical URLs, redirects and absolute links use the configured site URL, never a request-derived host, and no security decision trusts a request-derived host or protocol unless the reverse proxy overwrites the forwarded host and protocol headers (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/**`, `nuxt.config.ts` · Src: [23], [4], [5]
- **[SEC-WEB-PROTOTYPE-POLLUTION-SAFE] Prototype-pollution-safe handling** — Request and upstream JSON is consumed only as schema-parsed output and never deep-merged into configuration or state, and dynamic-key collections use `Map` or prototype-less objects.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/**`, `app/stores/**`, `shared/utils/**` · Src: [18], [12]

## 14. Platinum aims

- **[SEC-AIM-HEADERS-OBSERVATORY-TOP-GRADE] Top external header grade** — The production deployment earns the highest grade of the HTTP Observatory scoring for its security headers, with no test below full score.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Src: [30], [8], project: docs/security.md
- **[SEC-AIM-HSTS-PRELOAD-SUBMITTED] HSTS preload submitted when decided** — When the product documents a decision to preload, its base domain meets the HSTS preload submission requirements (a valid certificate, HTTP redirecting to HTTPS on the same host, every subdomain served over HTTPS, and a `Strict-Transport-Security` header on the base domain with `max-age` of at least 31536000, `includeSubDomains` and `preload`) and is listed on, or pending for, the preload list.
  Evidence: `runtime` · Diff: ✗ · Target: reach · Severity: low · Src: [35], [8], project: docs/security.md
- **[SEC-AIM-TRUSTED-TYPES-ENFORCED] Trusted Types enforced** — The enforced CSP requires Trusted Types for script sinks and restricts policy names to a documented allowlist with no permissive `default` policy, so in supporting browsers DOM XSS sinks accept only typed values and the production build reports zero Trusted Types violations.
  Evidence: `runtime` · Diff: ✗ · Target: reach · Severity: medium · Look: `server/utils/security/**` · Src: [34], [9], [10]

## Sources

[1] OWASP Top 10 A02:2025 Security Misconfiguration — https://owasp.org/Top10/2025/A02_2025-Security_Misconfiguration/ — fetched 2026-10-31 (2025 release)
[2] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] OWASP ASVS 5.0 V2 Validation and Business Logic — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md — fetched 2026-10-31 (ASVS 5.0.0)
[4] OWASP ASVS 5.0 V3 Web Frontend Security — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md — fetched 2026-10-31 (ASVS 5.0.0)
[5] OWASP ASVS 5.0 V4 API and Web Service — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x13-V4-API-and-Web-Service.md — fetched 2026-10-31 (ASVS 5.0.0)
[6] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md — fetched 2026-10-31 (ASVS 5.0.0)
[7] OWASP ASVS 5.0 V16 Security Logging and Error Handling — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md — fetched 2026-10-31 (ASVS 5.0.0)
[8] OWASP HTTP Security Response Headers Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html — fetched 2026-10-31 (current)
[9] OWASP Content Security Policy Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html — fetched 2026-10-31 (current)
[10] OWASP Cross Site Scripting Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[11] OWASP Server-Side Request Forgery Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[12] OWASP Nodejs Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[13] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[14] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html — fetched 2026-10-31 (current)
[15] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html — fetched 2026-10-31 (current)
[16] OWASP Denial of Service Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html — fetched 2026-10-31 (current)
[17] OWASP Session Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html — fetched 2026-10-31 (current)
[18] OWASP Prototype Pollution Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[19] web.dev Security headers quick reference — https://web.dev/articles/security-headers — fetched 2026-10-31 (current)
[20] web.dev Mitigate cross-site scripting with a strict CSP — https://web.dev/articles/strict-csp — fetched 2026-10-31 (current)
[21] Vue.js Security guide — https://vuejs.org/guide/best-practices/security — fetched 2026-10-31 (current docs; vue 3.5)
[22] RFC 9116 A File Format to Aid in Security Vulnerability Disclosure — https://www.rfc-editor.org/rfc/rfc9116 — fetched 2026-10-31 (March 2022)
[23] h3 v1 Request utilities (body, query, IP, host, protocol) — https://github.com/h3js/h3/blob/v1.15.5/docs/2.utils/1.request.md — fetched 2026-10-31 (h3 1.15.x docs)
[24] h3 v1 Event handler and error handling — https://github.com/h3js/h3/blob/v1.15.5/docs/1.guide/2.event-handler.md — fetched 2026-10-31 (h3 1.15.x docs)
[25] Zod API reference (URLs, object unknown keys) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (zod 4.6 docs)
[26] Zod 4.6 release notes (`z.compile()`, `z.withParser()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/blog/zod-4-6.mdx — fetched 2026-10-31 (zod 4.6)
[27] Nuxt Content configuration (markdown remark and rehype plugins) — https://github.com/nuxt/content/blob/v3.16.2/docs/content/docs/1.getting-started/3.configuration.md — fetched 2026-10-31 (@nuxt/content 3.16)
[28] Sentry Nuxt source maps — https://docs.sentry.io/platforms/javascript/guides/nuxt/sourcemaps/ — fetched 2026-10-31 (@sentry/nuxt 11.x docs)
[29] GitHub REST API — Check if private vulnerability reporting is enabled for a repository — https://docs.github.com/en/rest/repos/repos#check-if-private-vulnerability-reporting-is-enabled-for-a-repository — fetched 2026-10-31 (API version 2026-03-10)
[30] MDN HTTP Observatory: Tests and scoring — https://developer.mozilla.org/en-US/observatory/docs/tests_and_scoring — fetched 2026-10-31 (current)
[31] Nuxt Security documentation (parity benchmark, module not used) — https://nuxt-security.vercel.app/ — fetched 2026-10-31 (current)
[32] OWASP Top 10 A05:2025 Injection — https://owasp.org/Top10/2025/A05_2025-Injection/ — fetched 2026-10-31 (2025 release)
[33] OWASP Top 10 A09:2025 Security Logging and Alerting Failures — https://owasp.org/Top10/2025/A09_2025-Security_Logging_and_Alerting_Failures/ — fetched 2026-10-31 (2025 release)
[34] MDN CSP require-trusted-types-for directive — https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/require-trusted-types-for — fetched 2026-12-20 (current; Baseline 2026 newly available)
[35] HSTS Preload List — Submission Requirements — https://hstspreload.org/#submission-requirements — fetched 2026-12-20 (live page, unversioned)
