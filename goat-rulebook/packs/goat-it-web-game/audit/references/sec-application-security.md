# SEC — Application security

Security of the running Goat It web game: HTTP response headers and browser isolation, the nonce-based Content Security Policy, XSS and injection risks in Vue/Nuxt rendering, validation of every input reaching the server proxy, the outbound pipeline to the Goat It API, secret and configuration exposure in the client bundle and the production output, abuse and cost amplification (rate limiting, client-IP trust, fan-out, ReDoS), cookie flags and client storage, error leakage, security event logging, vulnerability disclosure, third-party resources and remaining web risks (CORS, open redirect, CSRF, Host header, prototype pollution).

The professional bar is a browser-facing product that enforces its security decisions at runtime, leaks nothing to clients, and whose documented policy matches what the production build actually sends.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Not in this category:** dependency vulnerabilities, package manager, Renovate and `.env*` in git → SUP · workflows → CICD · image and build secrets → PLAT · Sentry data collection, cookie consent → PRIV · timeouts, retries, cancellation → REL · alerting, log shipping, structured log schema → OPS · Cache Storage and runtime caching scope → PWA. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Content Security Policy](#1-content-security-policy)
- [2. XSS and injection](#2-xss-and-injection)
- [3. Input validation and injection](#3-input-validation-and-injection)
- [4. Abuse, DoS and cost amplification](#4-abuse-dos-and-cost-amplification)
- [Sources](#sources)

## 1. Content Security Policy

- **[SEC-CSP-SCRIPT-SRC-NONCE] Nonce-based script-src** — `script-src` is `'self'` plus a per-render nonce (optionally `'strict-dynamic'`), with no `'unsafe-inline'`, no `*`, `https:`, `http:` or `data:` source and no third-party host; eval-class allowances are covered by the no-eval-allowances check.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/security/**` · Src: [3], [9], [2], project: docs/security.md
- **[SEC-CSP-NONCE-ON-EVERY-SCRIPT] Nonce on every rendered script** — On every HTML route of the production build, including the 404 page, each `<script>` element of the rendered document carries the nonce of the response CSP header and the browser reports zero CSP violations.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Look: `tests/acceptance/features/security/**` · Src: [9], [3], project: docs/security.md
- **[SEC-CSP-NONCE-ENTROPY] Nonce entropy** — The nonce is generated per render by a cryptographically secure random generator with at least 128 bits of entropy, base64-encoded, and is never derived from time, a counter or request data.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/security/**` · Src: [3], [9]
- **[SEC-CSP-NONCE-FRESHNESS] Nonce freshness** — Two consecutive requests to the same server-rendered route return different nonces in both header and HTML, and no cache or revalidation rule serves HTML whose nonce was minted for an earlier response.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [3], [9]
- **[SEC-CSP-NO-PRERENDERED-NONCE] No nonce baked into prerendered pages** — Every prerendered route renders without scripts or is covered by a hash-based policy, so no nonce is frozen at build time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts` · Src: [3], [9]
- **[SEC-CSP-NONCE-STAMPING-SCOPE] Nonce stamping scope** — The nonce is attached only to framework-emitted script markup; application-rendered body HTML is never rewritten, so an injected `<script>` cannot inherit the nonce.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/security/**`, `server/plugins/csp-nonce/**` · Src: [3], project: docs/security.md
- **[SEC-CSP-NO-RUNTIME-PARSER-COMPILATION] No runtime parser compilation in client code** — Client code never builds schema parsers at runtime through dynamic code generation, which a CSP without eval-class allowances blocks (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `shared/**/*.ts` · Src: [10], [3]

## 2. XSS and injection

- **[SEC-XSS-TRUSTED-MARKDOWN-SOURCES] Trusted markdown sources only** — Content collections load only repository-owned files (no remote source, no user-authored markdown); any other source adds an HTML sanitizer, because the content pipeline ships no built-in sanitizer (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `content.config.ts`, `nuxt.config.ts`, `content/**` · Src: [11], [1], [4]

## 3. Input validation and injection

- **[SEC-VALIDATION-FAILURE-NO-ISSUE-TEXT] Validation failures echo no issue text or input** — Schema failures answer `400` with a fixed status message and the documented invalid-request error code, without validator issue text or echoed input, and never fall through to `500`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**` · Src: [5], [7], project: docs/security.md

## 4. Abuse, DoS and cost amplification

- **[SEC-ABUSE-RATE-LIMIT-429-CONTRACT] 429 contract** — Throttled responses answer `429` with `Retry-After` in seconds and the documented rate-limited error code.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `server/middleware/**` · Src: [8], [6], project: docs/security.md

## Sources

[1] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
[2] OWASP ASVS 5.0 V3 Web Frontend Security — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] OWASP Content Security Policy Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html — fetched 2026-10-31 (current)
[4] OWASP Cross Site Scripting Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[5] OWASP Nodejs Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[6] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[7] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html — fetched 2026-10-31 (current)
[8] OWASP Denial of Service Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html — fetched 2026-10-31 (current)
[9] web.dev Mitigate cross-site scripting with a strict CSP — https://web.dev/articles/strict-csp — fetched 2026-10-31 (current)
[10] Zod 4.6 release notes (`z.compile()`, `z.withParser()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/blog/zod-4-6.mdx — fetched 2026-10-31 (zod 4.6)
[11] Nuxt Content configuration (markdown remark and rehype plugins) — https://github.com/nuxt/content/blob/v3.16.2/docs/content/docs/1.getting-started/3.configuration.md — fetched 2026-10-31 (@nuxt/content 3.16)
