# SEC — http-server module

## Input validation and injection

- **[SEC-REQUEST-PAYLOAD-SCHEMA-VALIDATION] All request input is schema-validated before use** — Every request body, query and path parameter is validated against its schema at a validation boundary before its handler or any application logic uses it, every path identifier for its expected identifier type, and no handler parses raw request data by hand; no raw query, body or route-parameter value reaches a use case, data store or outbound call.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [20], [21], [3], [43], project: @decision
- **[SEC-REQUEST-UNKNOWN-KEY-STRIP-REJECT] Request schemas strip or reject unknown keys** — Every request schema, including a schema imported from a shared package, deliberately strips or rejects unknown keys as the documented policy states; none forwards an unknown key to application logic, a data store or an outbound call.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [22], [44], project: @decision
- **[SEC-STRICT-RESPONSE-SCHEMAS] Response schemas are strict** — Every response, each list element included, is validated against its declared, documented response contract and serializes only its declared, documented fields, so a field added to an entity later is not exposed unless the contract declares it; no persistence document, framework type or internal mapping output is returned raw, and no audience receives another audience's fields.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [22], [21], project: @decision
- **[SEC-INPUT-SIZE-COLLECTION-BOUNDS] Input sizes and collection counts are bounded** — Every string, array and numeric request input has an explicit bound taken from the documented domain or request limits, and every array and string declares its maximum in the validation schema, arrays also their documented minimum and uniqueness rule; the bound is enforced before any query or outbound call, an array over its bound fails with the documented invalid-request error, and a numeric limit over its maximum is clamped or rejected as documented.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [3], [7], [23], [24], [46], [44], project: @decision
- **[SEC-PATH-IDENTIFIER-PRE-PERSISTENCE-VALIDATION] Path identifiers are validated before use** — Every path identifier follows the documented naming and is validated for its expected identifier type before any query or outbound request is built; a missing or malformed identifier returns HTTP 400.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [20], [25], [26], [27], [28], project: @decision
- **[SEC-VALIDATION-FAILURE-HTTP-400] Validation failures return 400, never 500** — A validation failure returns HTTP 400 with the documented fixed validation error envelope and detail shape, never a raw exception, stack or uncurated input dump, and never falls through to the generic 500 path.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], [29], [21], [3], project: @decision
- **[SEC-REPEATED-QUERY-PARAMETER-HANDLING] Repeated query parameters are handled explicitly** — Each query parameter is declared as a scalar or an explicit array; a repeated scalar parameter returns HTTP 400 and never reaches application logic or an outbound call as an unexpected type.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [30], [22], [43]
- **[SEC-URL-HTTP-HTTPS-ALLOWLIST] Stored and returned URLs use a protocol allowlist** — Every URL accepted, stored or returned by the server is validated against the documented HTTP/HTTPS protocol allowlist, rejecting other URL schemes.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [22], project: @decision
- **[SEC-REQUEST-PROTOTYPE-CONFIG-POLLUTION-BARRIER] Request data cannot pollute prototypes or configuration** — Request and upstream data is consumed only as validated values and never deep-merged into configuration, state or prototype objects, and dynamic-key collections use maps or prototype-less objects.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [6], [3]
- **[SEC-INPUT-METHOD-ALLOWLIST] Method allowlist** — Every route accepts only explicitly declared HTTP methods; no method-less or catch-all handler accepts arbitrary verbs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [7]
- **[SEC-REQUEST-REGEX-CATASTROPHIC-BACKTRACKING-GUARD] Patterns applied to request data avoid catastrophic backtracking** — Every regular expression applied to request data or upstream strings has no nested or overlapping quantifiers and runs on length-bounded input, and no user input is compiled into a regular expression at runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], [3]
- **[SEC-BODY-ROUTE-JSON-ACCEPTANCE] Body-bearing routes accept only JSON** — Body-bearing routes accept only `application/json` and answer HTTP 415 otherwise; form-encoded, multipart and text bodies are rejected and no route parses a content type it does not consume.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [43], [30], [2], [35]

## HTTP security headers and response hardening

- **[SEC-BASELINE-SECURITY-HEADER-COVERAGE] Baseline security headers are sent on every response** — On the production build, every response, including error, non-JSON, static asset, health probe and unknown-path responses, carries each documented security response header with its documented value.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [9], [31], [42], project: @decision
- **[SEC-HSTS-HTTPS-SCOPE-REVIEW] HSTS is scoped to HTTPS with a minimum max-age** — `Strict-Transport-Security` is sent on HTTPS responses only, with a `max-age` of at least the documented minimum and never below `31536000`; `includeSubDomains` and `preload` are present only when every subdomain is HTTPS-only (`preload` only with the domain submitted to the preload list), are present once it is, and their omission until then is documented.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [10], project: @decision
- **[SEC-AIM-HSTS-PRELOAD-SUBMITTED] HSTS preload submitted when decided** — When the product documents a decision to preload, its base domain meets the preload submission requirements (valid certificate, HTTP redirecting to HTTPS on the same host, every subdomain served over HTTPS, and `max-age` of at least 31536000 with `includeSubDomains` and `preload` on the base domain) and is listed on, or pending for, the preload list.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [11], [9], project: @decision
- **[SEC-NOSNIFF-ON-EVERY-RESPONSE] nosniff and explicit content type on every response** — Every response, including JSON and error responses, carries `X-Content-Type-Options: nosniff` and an explicit `Content-Type` matching its body; JSON responses declare `application/json` with a UTF-8 charset and an API error is never served as HTML.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [12], [30]
- **[SEC-CORS-WILDCARD-CREDENTIAL-EXCLUSION] CORS follows the documented policy without reflection** — CORS is configured through the documented explicit origin, methods, allowed-headers and credentials settings: the origin is an explicit HTTPS allowlist or the documented wildcard default, enabling credentials requires an explicit origin list, no response reflects the request `Origin` or an arbitrary preflight header, and a wildcard origin is used only while credentials are disabled and no credential header is allowed.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [2], [10], [32], [33], project: @decision
- **[SEC-SENSITIVE-RESPONSE-NONCACHEABLE] Dynamic responses are not cacheable** — Every API, health, authentication-failure, validation-error and documentation-interface response sends `Cache-Control: no-store` and a `Vary` header covering every request input that changes it, so no such response is stored by any cache.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [2], project: @decision

## Rate limiting and abuse prevention

- **[SEC-BUSINESS-ROUTE-RATE-LIMIT] Every API route is rate limited** — Every public API route enforces an explicit request-rate window and budget drawn from validated integer configuration within the documented limits; no business route is exempt and a documented absence is a failure.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], [8], [34], [2], project: @decision
- **[SEC-CLIENT-IP-PROXY-TRUST-EXPLICIT] Client-IP trust is explicit** — Proxy trust is off by default and, when the limiter keys on client IP, a forwarded address is read only behind a proxy that controls the header, the deployment documenting that the proxy overwrites it, and through the framework's safe accessor; an unresolvable client IP is limited under a shared fallback key rather than exempted.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [8], [3], [7], [30], [43], project: @decision
- **[SEC-ABUSE-PROXY-OVERWRITES-FORWARDED-FOR] Reverse proxy overwrites the forwarded client IP** — Whenever production enables proxy trust, the maintainer confirms the reverse proxy overwrites the client-supplied `X-Forwarded-For` header instead of appending to it.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [3], project: @decision
- **[SEC-REQUEST-BODY-SIZE-LIMIT] Request bodies have an enforced size limit** — Every body-bearing route rejects a body above the documented limit with HTTP 413 before unbounded buffering, including when `Content-Length` is absent or invalid, and does not rely only on a framework default.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [8], [3], [30], [35], [43], [45], project: @decision
- **[SEC-ABUSE-LIMITER-STATE-SCOPE] Limiter state scope documented** — The documentation states whether limiter state is per instance, and every multi-replica deployment uses a shared store.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], project: @decision
- **[SEC-ABUSE-EDGE-SLOW-REQUEST-PROTECTION] Slow-request protection at the edge** — The maintainer confirms the production reverse proxy or edge of the documented deployment model enforces the documented header, body, send and keep-alive timeouts and a request-rate limit in front of the application server.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [8], project: @decision

## Secrets and configuration

- **[SEC-SECRET-DEFAULT-VALUE-ABSENCE] Secrets have no defaults** — No secret variable has a default in a configuration schema, constant or tracked environment template; startup fails when a secret is absent rather than falling back to a known value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], project: @decision
- **[SEC-CONFIG-VALIDATION-ERROR-VALUE-ECHO-PREVENTION] Configuration validation errors never echo values** — A missing or invalid environment value aborts startup with a message naming the variable and the failed rule, never the submitted value, a parsed configuration dump or another variable's value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [14], [15], project: @decision
- **[SEC-MINIMAL-HEALTH-OUTPUT] Health and probe output is minimal** — Health, liveness and readiness responses expose only the documented minimal status payload, with no connection string, upstream URL, environment name, version, error detail, stack trace or internal URL.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [13], [4], [36], project: @decision

## Error handling and information leakage

- **[SEC-UNEXPECTED-ERROR-GENERIC-500] Unexpected errors return a generic 500** — Every uncaught failure follows the documented containment path: only client-actionable domain errors and validation issues reach the client with their message, and every unknown or unmapped error is logged and returns HTTP 500 with the documented generic body, including its documented error code, and no stack, file path, dependency name, query or original message, while server logs carry only the documented non-request-derived error identity.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], [29], [37], [47], project: @decision
- **[SEC-PRODUCTION-404-500-INTERNAL-LEAKAGE-ABSENCE] Production error responses leak no internals** — On the production build, forced 404 and 500 responses on every response family contain no stack trace, source path, framework or runtime version, environment name, request header, database or persistence error text, query fragment, file path, raw infrastructure message or upstream body.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [4], [15], [29], project: @decision
- **[SEC-ERROR-RESPONSE-SHARED-ERROR-SHAPE] Every API error matches the documented error shape** — Every API error response conforms to the documented shared error shape carrying only its declared fields; no ad-hoc error object, upstream body or raw exception is serialized.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[SEC-ERRORS-CLIENT-VISIBLE-FIELDS-SAFE] Client-visible error fields are safe** — Server-created errors put only fixed, client-safe text in the fields that reach the client, keep diagnostics in fields that are not propagated, and never pass upstream or user text to the status message or status line.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [4], [15], [39], [47], project: @decision
- **[SEC-ERRORS-NO-DEV-ROUTES-PRODUCTION] No development or test routes in production** — The built server output exposes no devtools, playground, test, seed, reset or debug handler; its routes are limited to the documented route inventory.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [13], [16], project: @decision

## Security logging

- **[SEC-LOG-SENSITIVE-REQUEST-DATA-EXCLUSION] Server logs carry only allowlisted fields** — Server logs carry only the documented allowlisted non-sensitive fields and are free of personal data, and no production or development code path emits, through the logger, the console or ad-hoc logging, request or response bodies, request-bearing error details, request headers, cookies, authorization values, credential values, secrets, query strings, API keys, environment values, error data payloads or source IPs.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [17], [15], [14], [38], [39], project: @decision
- **[SEC-LOGGER-REDACTION-CREDENTIAL-PATHS] Logging configuration enforces allow-list and redaction** — Logging configuration enforces an allow-list and redaction policy covering every documented sensitive field (including authorization, cookie, token, API-key, client-address and user-agent fields), at top level and under request and header objects, so none reaches log output by default.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [17], [14], [40], [41], [15], project: @decision
- **[SEC-SECURITY-EVENT-STRUCTURED-LOGGING] Security-relevant events are logged** — Every documented security-relevant event, including for example rate-limit, request-guard, validation and authentication rejections, upstream authentication failures, refused redirects and schema drift, emits a named structured record with status and route, sampled or aggregated when noisy and containing no secret.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [17], [15], [48], [8], project: @decision
- **[SEC-LOGGING-INJECTION-SAFE] Logs are injection safe** — User and upstream values are logged as structured fields, never concatenated into message strings, and free-text fields pass a format check so CR/LF cannot forge log entries.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [15]

## Outbound requests and other request risks

- **[SEC-OUTBOUND-FIXED-DESTINATION] Outbound destinations are fixed by configuration** — Server code issues outbound requests only to configured destinations; no handler fetches a URL, host, port or scheme derived from request data.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [18], [13]
- **[SEC-OUTBOUND-VALIDATED-BASE-URL] Validated upstream base URL** — When the server calls an upstream, the upstream base URL is required, parsed as an absolute URL and `https:` in production (loopback and internal hosts exempt), and an invalid value aborts server boot.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [18], [1], [13], project: @decision
- **[SEC-OUTBOUND-ENCODED-PATH-SEGMENTS] Encoded upstream path segments** — When the server calls an upstream, upstream paths are built from constants with every segment percent-encoded and no request value concatenated into the path, so `..`, `%2e%2e` and `//` cannot escape the upstream base prefix.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [18], [49], project: @decision
- **[SEC-OUTBOUND-REDIRECTS-REFUSED] Upstream redirects refused** — When the server calls an upstream, upstream calls refuse redirects, so the upstream credential header never follows a cross-origin redirect.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [18], project: @decision
- **[SEC-OUTBOUND-HEADER-ALLOWLIST] Outbound header allowlist** — When the server calls an upstream, the upstream request carries only the documented allowlisted headers; client `Cookie`, `Authorization`, `Host` and `X-Forwarded-*` headers are never forwarded wholesale.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [18], [14], project: @decision
- **[SEC-OUTBOUND-FAILURES-NOT-REFLECTED] Upstream failures not reflected** — When the server calls an upstream, upstream status text, body, headers and messages are never forwarded verbatim; upstream authentication failures become a generic gateway error without detail, and only a schema-validated upstream error code (plus `Retry-After` on `429`) passes through.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], [14], project: @decision
- **[SEC-OUTBOUND-RESPONSES-VALIDATED] Upstream responses validated** — When the server calls an upstream, every upstream payload is parsed with its schema before mapping; only unrecognized-key drift is stripped, and any other mismatch becomes the documented gateway error.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[SEC-OUTBOUND-RESPONSE-SIZE-CAPPED] Upstream response size capped** — When the server calls an upstream, the upstream response body is size-capped before parsing, or the uncapped size is documented as a known limitation with its compensating controls.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [18], [3], project: @decision
- **[SEC-ABUSE-NO-UPSTREAM-FAN-OUT] No upstream fan-out** — When the server calls an upstream, one client request triggers at most one upstream call plus the documented bounded retries, non-idempotent calls are never multiplied, and no handler loops over a client-supplied array issuing upstream requests.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [8], [13], project: @decision
- **[SEC-WEB-NO-OPEN-REDIRECT] No open redirect** — No request-supplied, query or cookie value reaches a redirect or navigation sink without a same-origin allowlist, and external navigation receives constants only.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [10], project: @decision
- **[SEC-WEB-CSRF-POSTURE] CSRF posture** — Every state-changing endpoint requires a non-CORS-safelisted content type, and no cookie is the sole authorization for a write.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [10], [43]
- **[SEC-WEB-HOST-HEADER-TRUST] Host and forwarded-header trust** — Canonical URLs, redirects and absolute links use the configured site URL, never a request-derived host, and no security decision trusts a request-derived host or protocol unless the reverse proxy overwrites the forwarded headers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [10], [7], [43]

## Vulnerability disclosure

- **[SEC-DISCLOSURE-SECURITY-TXT-VALID] security.txt served and valid** — The `security.txt` well-known resource on the production host returns `200` as `text/plain; charset=utf-8` over HTTPS (not an HTML catch-all or 404 page), with at least one `Contact:` URI matching the security policy, exactly one future `Expires:` in RFC 3339 format under one year ahead and a `Canonical:` equal to its retrieval URI.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [19]

## Sources

[1] OWASP ASVS 5.0 V2 Validation and Business Logic — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md (fetched 2026-11-04; ASVS 5.0.0)
[2] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[3] OWASP Nodejs Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[4] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html — fetched 2026-10-31 (current)
[5] OWASP API Security Top 10 2023 — https://owasp.org/API-Security/editions/2023/en/0x11-t10/ (fetched 2026-11-04)
[6] OWASP Prototype Pollution Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html (fetched 2026-11-04)
[7] OWASP ASVS 5.0 V4 API and Web Service — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x13-V4-API-and-Web-Service.md — fetched 2026-10-31 (ASVS 5.0.0)
[8] OWASP Denial of Service Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html (fetched 2026-11-04)
[9] OWASP HTTP Security Response Headers Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html (fetched 2026-11-04)
[10] OWASP ASVS 5.0 V3 Web Frontend Security — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md — fetched 2026-10-31 (ASVS 5.0.0)
[11] HSTS Preload List — Submission Requirements — https://hstspreload.org/#submission-requirements — fetched 2026-12-20 (live page, unversioned)
[12] web.dev Security headers quick reference — https://web.dev/articles/security-headers — fetched 2026-10-31 (current)
[13] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md (fetched 2026-11-04; ASVS 5.0.0)
[14] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (fetched 2026-11-04)
[15] OWASP ASVS 5.0 V16 Security Logging and Error Handling — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md — fetched 2026-10-31 (ASVS 5.0.0)
[16] OWASP Top 10 A02:2025 Security Misconfiguration — https://owasp.org/Top10/2025/A02_2025-Security_Misconfiguration/ — fetched 2026-10-31 (2025 release)
[17] OWASP Logging Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (fetched 2026-11-04)
[18] OWASP Server-Side Request Forgery Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[19] RFC 9116 A File Format to Aid in Security Vulnerability Disclosure — https://www.rfc-editor.org/rfc/rfc9116 — fetched 2026-10-31 (March 2022)
[20] NestJS Validation — https://docs.nestjs.com/techniques/validation (fetched 2026-11-04; NestJS 12 docs)
[21] nestjs-zod README and ZodValidationPipe — https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04; nestjs-zod 5.5.0)
[22] Zod API Reference (objects, unknown keys, URL schema) — https://zod.dev/api (fetched 2026-11-04; zod 4.6.7)
[23] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-11-04 (repo master)
[24] Performance budgets 101 (web.dev): https://web.dev/articles/performance-budgets-101 (fetched 2026-11-04)
[25] NestJS MongoDB — https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04; NestJS 12 docs)
[26] Mongoose Validation — https://mongoosejs.com/docs/validation.html (fetched 2026-11-04; Mongoose 9.11.4)
[27] NestJS — Controllers: https://docs.nestjs.com/controllers (fetched 2026-11-04)
[28] RFC 9110 — HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110.html (fetched 2026-11-04)
[29] NestJS Exception Filters — https://docs.nestjs.com/exception-filters (fetched 2026-11-04; NestJS 12 docs)
[30] Fastify Server Reference (bodyLimit, trustProxy, request limits) — https://fastify.dev/docs/latest/Reference/Server/ (fetched 2026-11-04; Fastify 5.12.8)
[31] NestJS Helmet — https://docs.nestjs.com/security/helmet (fetched 2026-11-04; NestJS 12 docs)
[32] NestJS CORS — https://docs.nestjs.com/security/cors (fetched 2026-11-04; NestJS 12 docs)
[33] NestJS — Fastify adapter (performance): https://docs.nestjs.com/techniques/performance (fetched 2026-11-04)
[34] NestJS Rate Limiting — https://docs.nestjs.com/security/rate-limiting (fetched 2026-11-04; NestJS 12 docs)
[35] Fastify Recommendations — https://fastify.dev/docs/latest/Guides/Recommendations/ (fetched 2026-11-04; Fastify 5.12.8)
[36] NestJS Terminus Health Checks — https://docs.nestjs.com/recipes/terminus (fetched 2026-11-04; NestJS 12 docs)
[37] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-11-04 (repo master)
[38] Pino — API documentation (level, redact, timestamp) — https://github.com/pinojs/pino/blob/v10.3.1/docs/api.md — fetched 2026-11-04 (docs v10.3.1; library pino 10.3.1)
[39] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[40] pino Redaction — https://github.com/pinojs/pino/blob/main/docs/redaction.md (fetched 2026-11-04; pino 10.3.1)
[41] pino — Redaction: https://getpino.io/#/docs/redaction (fetched 2026-11-04)
[42] MDN HTTP Observatory: Tests and scoring — https://developer.mozilla.org/en-US/observatory/docs/tests_and_scoring — fetched 2026-10-31 (current)
[43] h3 v1 Request utilities (body, query, IP, host, protocol) — https://github.com/h3js/h3/blob/v1.15.5/docs/2.utils/1.request.md — fetched 2026-10-31 (h3 1.15.x docs)
[44] Zod API reference (URLs, object unknown keys) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (zod 4.6 docs)
[45] Nuxt Security documentation (parity benchmark, module not used) — https://nuxt-security.vercel.app/ — fetched 2026-10-31 (current)
[46] Google SRE Book, Ch. 22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (2017)
[47] h3 v1 Event handler and error handling — https://github.com/h3js/h3/blob/v1.15.5/docs/1.guide/2.event-handler.md — fetched 2026-10-31 (h3 1.15.x docs)
[48] OWASP Top 10 A09:2025 Security Logging and Alerting Failures — https://owasp.org/Top10/2025/A09_2025-Security_Logging_and_Alerting_Failures/ — fetched 2026-10-31 (2025 release)
[49] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
