# SEC — Application security

Security of the running Goat It web game: HTTP response headers and browser isolation, the nonce-based Content Security Policy, XSS and injection risks in Vue/Nuxt rendering, validation of every input reaching the server proxy, the outbound pipeline to the Goat It API, secret and configuration exposure in the client bundle and the production output, abuse and cost amplification (rate limiting, client-IP trust, fan-out, ReDoS), cookie flags and client storage, error leakage, security event logging, vulnerability disclosure, third-party resources and remaining web risks (CORS, open redirect, CSRF, Host header, prototype pollution).

The professional bar is a browser-facing product that enforces its security decisions at runtime, leaks nothing to clients, and whose documented policy matches what the production build actually sends.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Not in this category:** dependency vulnerabilities, package manager, Renovate and `.env*` in git → SUP · workflows → CICD · image and build secrets → PLAT · Sentry data collection, cookie consent → PRIV · timeouts, retries, cancellation → REL · alerting, log shipping, structured log schema → OPS · Cache Storage and runtime caching scope → PWA. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Content Security Policy](#1-content-security-policy)
- [2. XSS and injection](#2-xss-and-injection)
- [3. Outbound requests and other request risks](#3-outbound-requests-and-other-request-risks)
- [4. Rate limiting and abuse prevention](#4-rate-limiting-and-abuse-prevention)
- [5. Third-party resources](#5-third-party-resources)
- [6. Outbound requests and other request risks](#6-outbound-requests-and-other-request-risks)
- [7. Input validation and injection](#7-input-validation-and-injection)
- [8. Error handling and information leakage](#8-error-handling-and-information-leakage)
- [9. Security logging](#9-security-logging)
- [10. Abuse, DoS and cost amplification](#10-abuse-dos-and-cost-amplification)
- [Sources](#sources)

## 1. Content Security Policy

- **[SEC-CSP-SCRIPT-SRC-NONCE] Nonce-based script-src** — `script-src` is `'self'` plus a per-render nonce (optionally `'strict-dynamic'`), with no `'unsafe-inline'`, no `*`, `https:`, `http:` or `data:` source and no third-party host; eval-class allowances are covered by the no-eval-allowances check.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/security/**` · Src: [5], [13], [3], project: docs/security.md
- **[SEC-CSP-NONCE-ON-EVERY-SCRIPT] Nonce on every rendered script** — On every HTML route of the production build, including the 404 page, each `<script>` element of the rendered document carries the nonce of the response CSP header and the browser reports zero CSP violations.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Look: `tests/acceptance/features/security/**` · Src: [13], [5], project: docs/security.md
- **[SEC-CSP-NONCE-ENTROPY] Nonce entropy** — The nonce is generated per render by a cryptographically secure random generator with at least 128 bits of entropy, base64-encoded, and is never derived from time, a counter or request data.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**` · Src: [5], [13]
- **[SEC-CSP-NONCE-FRESHNESS] Nonce freshness** — Two consecutive requests to the same server-rendered route return different nonces in both header and HTML, and no cache or revalidation rule serves HTML whose nonce was minted for an earlier response.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5], [13]
- **[SEC-CSP-NO-PRERENDERED-NONCE] No nonce baked into prerendered pages** — Every prerendered route renders without scripts or is covered by a hash-based policy, so no nonce is frozen at build time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [5], [13]
- **[SEC-CSP-NONCE-STAMPING-SCOPE] Nonce stamping scope** — The nonce is attached only to framework-emitted script markup; application-rendered body HTML is never rewritten, so an injected `<script>` cannot inherit the nonce.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/security/**`, `server/plugins/csp-nonce/**` · Src: [5], project: docs/security.md
- **[SEC-CSP-NO-RUNTIME-PARSER-COMPILATION] No runtime parser compilation in client code** — Client code never builds schema parsers at runtime through dynamic code generation, which a CSP without eval-class allowances blocks (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `shared/**/*.ts` · Src: [14], [5]

## 2. XSS and injection

- **[SEC-XSS-TRUSTED-MARKDOWN-SOURCES] Trusted markdown sources only** — Content collections load only repository-owned files (no remote source, no user-authored markdown); any other source adds an HTML sanitizer, because the content pipeline ships no built-in sanitizer (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `content.config.ts`, `nuxt.config.ts`, `content/**` · Src: [15], [1], [6]

## 3. Outbound requests and other request risks

- **[SEC-OUTBOUND-VALIDATED-BASE-URL] Validated upstream base URL** — The upstream base URL is required, parsed as an absolute URL and `https:` in production (loopback and internal hosts exempt), and an invalid value aborts server boot.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/env/**`, `server/plugins/env-validation/**` · Src: [7], [2], [4], project: docs/security.md
- **[SEC-OUTBOUND-ENCODED-PATH-SEGMENTS] Encoded upstream path segments** — Upstream paths are built from constants with every segment percent-encoded and no request value concatenated into the path, so `..`, `%2e%2e` and `//` cannot escape the API prefix.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [7], [1], project: docs/security.md
- **[SEC-OUTBOUND-REDIRECTS-REFUSED] Upstream redirects refused** — Upstream calls refuse redirects, so the API-key header never follows a cross-origin redirect.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [7], project: docs/security.md
- **[SEC-OUTBOUND-HEADER-ALLOWLIST] Outbound header allowlist** — The upstream request carries only the documented allowlisted headers (the API key and a validated `Accept-Language`); client `Cookie`, `Authorization`, `Host` and `X-Forwarded-*` headers are never forwarded wholesale.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [7], [10]
- **[SEC-OUTBOUND-FAILURES-NOT-REFLECTED] Upstream failures not reflected** — Upstream status text, body, headers and messages are never forwarded verbatim; upstream authentication failures become a generic gateway error without detail, and only a schema-validated upstream error code (plus `Retry-After` on `429`) passes through.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [11], [10], project: docs/security.md
- **[SEC-OUTBOUND-RESPONSES-VALIDATED] Upstream responses validated** — Every upstream payload is parsed with its schema before mapping; only unrecognized-key drift is stripped, and any other mismatch becomes the documented gateway error.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**`, `server/api/**` · Src: [2], [9], project: docs/security.md
- **[SEC-OUTBOUND-RESPONSE-SIZE-CAPPED] Upstream response size capped** — The upstream response body is size-capped before parsing, or the uncapped size is documented as a known limitation with its compensating controls.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**` · Src: [7], [8], project: docs/security.md

## 4. Rate limiting and abuse prevention

- **[SEC-ABUSE-NO-UPSTREAM-FAN-OUT] No upstream fan-out** — One client request triggers at most one upstream call plus the documented bounded retries, non-idempotent calls are never multiplied, and no handler loops over a client-supplied array issuing upstream requests.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/api/**`, `server/utils/goat-it-api/**` · Src: [12], [4], project: docs/security.md

## 5. Third-party resources

- **[SEC-THIRD-PARTY-SDK-BUNDLED-FIRST-PARTY] Monitoring SDK bundled first-party** — The browser monitoring SDK is bundled from the package registry, not loaded from a CDN loader snippet or an inline script without a nonce, and it sends events only to the DSN-derived ingest origin.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**` · Src: [5], [13], project: docs/security.md

## 6. Outbound requests and other request risks

- **[SEC-WEB-NO-CORS-HEADERS] No CORS headers** — The same-origin app emits no `Access-Control-Allow-*` header, never reflects `Origin` and never sends `Access-Control-Allow-Credentials: true`.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `server/**` · Src: [9], [3]

## 7. Input validation and injection

- **[SEC-VALIDATION-FAILURE-NO-ISSUE-TEXT] Validation failures echo no issue text or input** — Schema failures answer `400` with a fixed status message and the documented invalid-request error code, without validator issue text or echoed input, and never fall through to `500`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [8], [11], project: docs/security.md
- **[SEC-BODY-ROUTE-JSON-ACCEPTANCE] Body-bearing routes accept only JSON** — Body-bearing API routes accept only `application/json` and answer `415` otherwise, because the body reader also parses `application/x-www-form-urlencoded` (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/utils/security/**` · Src: [16], [9]

## 8. Error handling and information leakage

- **[SEC-UNEXPECTED-ERROR-INTERNAL-CODE] Unexpected handler errors carry the internal-error code** — Non-HTTP errors in API handlers become `500` with the documented internal-error code, and no raw `Error` escapes with its message (verified: h3 1.15).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [17], [11], project: docs/security.md

## 9. Security logging

- **[SEC-LOGGING-NAMED-SECURITY-EVENTS] Named security events are logged** — Rate-limit rejections, body-guard rejections, validation failures, upstream authentication failures, refused redirects and schema drift each emit a named server log event, aggregated or sampled when noisy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/middleware/**`, `server/utils/goat-it-api/**` · Src: [18], [19], [12]

## 10. Abuse, DoS and cost amplification

- **[SEC-ABUSE-RATE-LIMIT-429-CONTRACT] 429 contract** — Throttled responses answer `429` with `Retry-After` in seconds and the documented rate-limited error code.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/middleware/**` · Src: [12], [9], project: docs/security.md

## Sources

[1] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
[2] OWASP ASVS 5.0 V2 Validation and Business Logic — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] OWASP ASVS 5.0 V3 Web Frontend Security — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md — fetched 2026-10-31 (ASVS 5.0.0)
[4] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md — fetched 2026-10-31 (ASVS 5.0.0)
[5] OWASP Content Security Policy Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html — fetched 2026-10-31 (current)
[6] OWASP Cross Site Scripting Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[7] OWASP Server-Side Request Forgery Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[8] OWASP Nodejs Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[9] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[10] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html — fetched 2026-10-31 (current)
[11] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html — fetched 2026-10-31 (current)
[12] OWASP Denial of Service Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html — fetched 2026-10-31 (current)
[13] web.dev Mitigate cross-site scripting with a strict CSP — https://web.dev/articles/strict-csp — fetched 2026-10-31 (current)
[14] Zod 4.6 release notes (`z.compile()`, `z.withParser()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/blog/zod-4-6.mdx — fetched 2026-10-31 (zod 4.6)
[15] Nuxt Content configuration (markdown remark and rehype plugins) — https://github.com/nuxt/content/blob/v3.16.2/docs/content/docs/1.getting-started/3.configuration.md — fetched 2026-10-31 (@nuxt/content 3.16)
[16] h3 v1 Request utilities (body, query, IP, host, protocol) — https://github.com/h3js/h3/blob/v1.15.5/docs/2.utils/1.request.md — fetched 2026-10-31 (h3 1.15.x docs)
[17] h3 v1 Event handler and error handling — https://github.com/h3js/h3/blob/v1.15.5/docs/1.guide/2.event-handler.md — fetched 2026-10-31 (h3 1.15.x docs)
[18] OWASP ASVS 5.0 V16 Security Logging and Error Handling — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md — fetched 2026-10-31 (ASVS 5.0.0)
[19] OWASP Top 10 A09:2025 Security Logging and Alerting Failures — https://owasp.org/Top10/2025/A09_2025-Security_Logging_and_Alerting_Failures/ — fetched 2026-10-31 (2025 release)
