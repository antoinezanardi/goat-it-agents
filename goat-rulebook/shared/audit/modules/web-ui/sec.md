# SEC — web-ui module

## HTTP security headers and response hardening

- **[SEC-REFERRER-POLICY-STRICT] Strict Referrer-Policy** — `Referrer-Policy` is `strict-origin-when-cross-origin` or stricter (`same-origin`, `no-referrer`), so outbound links never receive in-app paths or query strings.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], [2]
- **[SEC-LEGACY-FRAMING-FALLBACK] Legacy framing fallback** — Responses send `X-Frame-Options: DENY` alongside the CSP `frame-ancestors 'none'` directive for browsers without CSP Level 2; `SAMEORIGIN` and `ALLOW-FROM` values are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2]
- **[SEC-PERMISSIONS-POLICY-DENY-UNUSED] Permissions-Policy denies unused features** — `Permissions-Policy` disables every powerful browser feature the product does not use (at least camera, microphone, geolocation, display capture, payment and USB), and grants no feature to `*`.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], [3]
- **[SEC-CROSS-ORIGIN-ISOLATION-POLICIES] Cross-origin isolation policies** — Documents send `Cross-Origin-Opener-Policy: same-origin` and responses send `Cross-Origin-Resource-Policy: same-origin` or `same-site`; `Cross-Origin-Embedder-Policy` appears only when a documented feature requires cross-origin isolation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [4], [2]
- **[SEC-AIM-HEADERS-OBSERVATORY-TOP-GRADE] Top external header grade** — The production deployment earns the highest grade of the HTTP Observatory scoring for its security headers, with no test below full score.
  Evidence: `manual` · Diff: ✗ · Severity: low · Src: [5], [1], project: @decision
- **[SEC-WEB-NO-CORS-HEADERS] No CORS headers** — The same-origin app emits no `Access-Control-Allow-*` header, never reflects `Origin` and never sends `Access-Control-Allow-Credentials: true`.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], [2]

## Content Security Policy

- **[SEC-CSP-BASELINE-DIRECTIVES] CSP baseline directives** — The enforced policy contains `default-src 'self'`, `object-src 'none'`, `base-uri 'self'` or `'none'`, `form-action 'self'` and `frame-ancestors 'none'`, and is delivered as an HTTP header, never only through `<meta http-equiv>`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [6], [2], [4]
- **[SEC-CSP-ENFORCED-ON-HTML] Enforced CSP on every HTML response** — Every HTML response of the production build, including 404 and 500 error pages, carries `Content-Security-Policy`, not only `Content-Security-Policy-Report-Only`.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [1], [6], [2]
- **[SEC-CSP-ENFORCE-MODE-DEPLOYED] Enforce mode in deployed environments** — The CSP is enforced in every deployed environment; report-only mode is limited to non-deployed environments, the disabled mode is never deployed and any mode switch accepts only the documented modes.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [6], project: @decision
- **[SEC-CSP-NO-EVAL-ALLOWANCES] No eval-class allowances** — `'unsafe-eval'` is absent from `script-src`; `'wasm-unsafe-eval'` is present only while a documented client-side WebAssembly feature requires it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [6], [7], project: @decision
- **[SEC-CSP-STYLE-SRC-SCOPE] style-src scope** — `style-src` is `'self'` plus `'unsafe-inline'` only with its documented reason; no style nonce or hash is mixed in (it would cancel `'unsafe-inline'`) and no third-party style host is listed.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], project: @decision
- **[SEC-CSP-MINIMAL-FETCH-DIRECTIVES] Minimal fetch directives** — `connect-src` is `'self'` plus only the exact error-monitoring ingest origin derived from a valid DSN (never a wildcard host, `https:` or `*`), and every other fetch directive lists only the documented origins in use, with no wildcard, scheme-only or undocumented third-party source.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [4], project: @decision
- **[SEC-CSP-VIOLATION-REPORTING] CSP violation reporting** — When violation reporting is configured, the policy declares a `report-to` group with a matching `Reporting-Endpoints` header targeting a same-origin endpoint that accepts `application/reports+json`, answers `204`, is rate limited and logs reports in a bounded form; without configured reporting the check is N/A.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], [2], [8]
- **[SEC-AIM-TRUSTED-TYPES-ENFORCED] Trusted Types enforced** — The enforced CSP requires Trusted Types for script sinks and restricts policy names to a documented allowlist with no permissive `default` policy, so in supporting browsers DOM XSS sinks accept only typed values and the production build reports zero Trusted Types violations.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [9], [6], [10]

## XSS and injection

- **[SEC-XSS-NO-DANGEROUS-DOM-SINKS] No dangerous DOM sinks** — `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `srcdoc` and `Range.createContextualFragment` are absent from client and shared code, or receive only constants.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [10], [7], [11]
- **[SEC-XSS-SAFE-EXTERNAL-LINKS] Safe external links** — Every link opening a new browsing context renders a `rel` containing `noopener`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11]
- **[SEC-XSS-URL-SCHEME-ALLOWLIST] URL-scheme allowlist for bound URLs** — Every data-driven URL bound to a navigation or resource attribute is validated against an explicit scheme allowlist before render, rejecting `javascript:`, `data:` and other undocumented schemes.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [12], [11], [7], [10]
- **[SEC-XSS-PLAIN-TEXT-LOCALE-MESSAGES] Plain-text locale messages** — Locale message values contain no HTML markup, no translated message is rendered as raw HTML, and message keys are never built from API or user input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [10]

## Cookies and client storage

- **[SEC-COOKIES-EXPLICIT-SAMESITE] Explicit SameSite** — Every cookie sets `sameSite` to `lax` or `strict` explicitly, through shared defaults or per-cookie options; `none` appears only with `secure` and a written reason.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [13], [2]
- **[SEC-COOKIES-SECURE-FLAG] Secure flag** — Every cookie is set with `secure: true` in production.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [13], [2]
- **[SEC-COOKIES-LEAST-PRIVILEGE-SCOPE] Least-privilege cookie scope** — Cookies set no `domain` attribute (host-only) and a `path` of `/` or narrower, and any cookie that client code never reads is `httpOnly`, with client-read preference cookies as the documented exception.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [13], [2]
- **[SEC-COOKIES-VALUES-VALIDATED-ON-READ] Cookie values validated on read** — Every cookie value is treated as untrusted input: enumerated values are checked against their allowed set before use or forwarding, and structured cookies are parsed with a schema and fall back to defaults on failure.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], [13]
- **[SEC-COOKIES-NO-SECRETS-IN-CLIENT-STORAGE] No secrets in client storage** — Local storage, session storage, IndexedDB and cookies hold no token, API key or personal data, and every key written is enumerable from source.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [13], [10]

## Secrets and configuration

- **[SEC-SECRETS-SOURCE-MAPS-CONFIG] Source maps not published by configuration** — Production keeps client source maps disabled, or generates hidden source maps that the source-map upload configuration deletes after upload.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [15], [16]
- **[SEC-SECRETS-NO-PUBLIC-SOURCE-MAPS] No source map in the public output** — The built public output contains no source map file and no JavaScript chunk ends with a `sourceMappingURL` comment.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [15], [16]

## Third-party resources

- **[SEC-THIRD-PARTY-ORIGIN-INVENTORY] Third-party origin inventory** — Every third-party origin the browser contacts is documented and matches both the content security policy and the rendered HTML; fonts, images and scripts are self-hosted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [6], project: @decision
- **[SEC-THIRD-PARTY-SRI-EXTERNAL-ASSETS] SRI on external assets** — Every externally hosted script or stylesheet carries an `integrity` attribute with a SHA-384 or stronger digest, a `crossorigin` attribute and a version-pinned URL.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [2], [6]
- **[SEC-THIRD-PARTY-SDK-BUNDLED-FIRST-PARTY] Monitoring SDK bundled first-party** — Any browser monitoring SDK is bundled from the package registry, not loaded from a CDN loader snippet or an inline script without a nonce, and it sends events only to the DSN-derived ingest origin.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [17], project: @decision

## Sources

[1] OWASP HTTP Security Response Headers Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html — fetched 2026-10-31 (current)
[2] OWASP ASVS 5.0 V3 Web Frontend Security — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[4] web.dev Security headers quick reference — https://web.dev/articles/security-headers — fetched 2026-10-31 (current)
[5] MDN HTTP Observatory: Tests and scoring — https://developer.mozilla.org/en-US/observatory/docs/tests_and_scoring — fetched 2026-10-31 (current)
[6] OWASP Content Security Policy Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html — fetched 2026-10-31 (current)
[7] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
[8] OWASP ASVS 5.0 V16 Security Logging and Error Handling — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md — fetched 2026-10-31 (ASVS 5.0.0)
[9] MDN CSP require-trusted-types-for directive — https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/require-trusted-types-for — fetched 2026-12-20 (current; Baseline 2026 newly available)
[10] OWASP Cross Site Scripting Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[11] Vue.js Security guide — https://vuejs.org/guide/best-practices/security — fetched 2026-10-31 (current docs; vue 3.5)
[12] Zod API reference (URLs, object unknown keys) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (zod 4.6 docs)
[13] OWASP Session Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html — fetched 2026-10-31 (current)
[14] OWASP ASVS 5.0 V2 Validation and Business Logic — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md — fetched 2026-10-31 (ASVS 5.0.0)
[15] Sentry Nuxt source maps — https://docs.sentry.io/platforms/javascript/guides/nuxt/sourcemaps/ — fetched 2026-10-31 (@sentry/nuxt 11.x docs)
[16] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md — fetched 2026-10-31 (ASVS 5.0.0)
[17] web.dev Mitigate cross-site scripting with a strict CSP — https://web.dev/articles/strict-csp — fetched 2026-10-31 (current)
