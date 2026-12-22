# SEC — Application security

Security of the running Goat It API across authentication and authorization, input validation and injection resistance, response hardening, abuse controls, secret and configuration handling, error and log leakage, vulnerability disclosure and documentation exposure. The bar is the professional standard for a server-to-server API consumed by the first-party game; browser-only controls such as CSP nonces, cookie flags and DOM sinks belong to the web clients. Known limitations recorded in the mapped decision documents, outside the `## GOAT audit decisions` sections, are binding audit decisions: a conformance check whose criterion is exactly one of them is `DECIDED` (cite the decision doc line), never `FAIL`. A GOAT decision note never yields `DECIDED`: until its checklist amendment lands, a matching finding is reported as `FAIL` with `decision recorded, checklist not yet amended — <doc>:<line>`. A check that demands a control outside those documented limitations is evaluated normally.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** dependency vulnerabilities, Renovate, `.env*` in git → SUP · workflows and CI governance → CICD · Docker image secrets, base image and non-root user → PLAT · error-tracking PII → PRIV · timeouts, retries, cancellation → REL · alerting and log shipping → OPS · Mongo schema and persistence validation → DATA

## Contents

- [1. Authentication and authorization](#1-authentication-and-authorization)
- [2. Input validation and injection](#2-input-validation-and-injection)
- [3. HTTP security headers and response hardening](#3-http-security-headers-and-response-hardening)
- [4. Rate limiting and abuse prevention](#4-rate-limiting-and-abuse-prevention)
- [5. Secrets and configuration](#5-secrets-and-configuration)
- [6. Swagger and documentation exposure](#6-swagger-and-documentation-exposure)
- [7. Error handling and information leakage](#7-error-handling-and-information-leakage)
- [8. Security logging](#8-security-logging)
- [Sources](#sources)

## 1. Authentication and authorization

- **[SEC-BUSINESS-ROUTE-AUDIENCE-KEY-GUARD] Every business route is guarded by the audience API key** — Every non-public endpoint requires exactly one valid API key matching its audience; only endpoints documented as public are reachable without a key.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**`, `src/infrastructure/api/auth/providers/**` · Src: [5], [9], [1], project: docs/security.md
- **[SEC-API-KEY-CONSTANT-TIME-COMPARISON] API keys are compared in constant time** — Incoming keys are compared against the stored digest in constant time without plaintext comparison; byte lengths are compared first and no direct equality or buffer comparison touches key material (verified: node:crypto 26.13.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/auth/helpers/**`, `src/infrastructure/api/auth/providers/**` · Src: [6], [15], project: docs/security.md
- **[SEC-MISSING-INVALID-KEY-UNIFORM-401] Missing and invalid keys return the same 401 envelope** — Missing and invalid API-key credentials return the same HTTP 401 error envelope with no expected hash, key length, prefix or comparison detail; authentication failures never return 403 or 500.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/auth/helpers/**`, `src/infrastructure/api/auth/errors/**` · Src: [6], [8]
- **[SEC-API-KEY-DEDICATED-HEADER-SOURCE] The API key is accepted only from its dedicated header** — The documented dedicated request header is the only accepted credential source; no query parameter, cookie, request body or other header supplies an API key.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/auth/**` · Src: [2], project: docs/security.md
- **[SEC-ADMIN-GAME-KEY-ISOLATION] Admin and game keys are not interchangeable** — Each audience accepts only its own documented API key and rejects a key of the other audience with HTTP 401, and startup rejects equal key values so the two audiences cannot collapse.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `src/infrastructure/api/auth/providers/**`, `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**` · Src: [5], [9], [1], project: docs/security.md
- **[SEC-PLAINTEXT-KEY-BOOT-REMOVAL] Plaintext keys do not survive boot** — After startup completes, plaintext API-key values and their hashing secret are removed from the process environment so later code and child processes cannot read them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/providers/**`, `src/app/**`, `src/infrastructure/api/config/**` · Src: [16], [4], project: docs/security.md
- **[SEC-CREDENTIAL-HASHING-API-KEY-SCOPE] Credential hashing is scoped to API keys** — Credential hashing is used only for API keys; no password, passphrase or interactive user credential is stored or hashed by the API.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/auth/helpers/**` · Src: [6], [4]
- **[SEC-ROUTE-NAMESPACE-GUARD-AUDIENCE-MATCH] Route namespaces match guard audiences** — Every admin-guarded endpoint is mounted under the documented admin namespace and every game-guarded endpoint outside it, so route prefixes and guard audiences cannot diverge from the documented contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [9], project: docs/architecture.md

## 2. Input validation and injection

- **[SEC-DATABASE-QUERY-REQUEST-OPERATOR-BARRIER] Database queries cannot receive request operators** — Request data reaches persistence only as validated scalar values or identifiers; no request-supplied key is interpreted as a query operator in a filter, update or aggregation pipeline.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/**`, `src/contexts/*/application/mappers/**`, `src/shared/application/dto/**` · Src: [7], [13], [14]
- **[SEC-BODY-ROUTE-JSON-ACCEPTANCE] Body-bearing routes accept only JSON** — Only `application/json` is accepted on body-bearing methods; form-encoded, multipart and text bodies receive HTTP 415, and no route parses a content type it does not consume.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [19], [2], [20]

## 3. HTTP security headers and response hardening

- **[SEC-CORS-API-KEY-HEADER-EXCLUSION] CORS does not expose the API-key header** — The API-key credential header is absent from Access-Control-Allow-Headers; only the documented allowed headers are advertised.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/cors/**` · Src: [10], project: docs/security.md
- **[SEC-SECURITY-HEADERS-CONFIGURED-EVERY-RESPONSE] Baseline security headers are applied to every response** — Every HTTP response, including error and non-JSON responses, carries the documented baseline security headers with their documented values, as established by the server configuration.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/app/app.module.ts` · Src: [17], [18], project: docs/security.md
- **[SEC-HTML-ONLY-DOCUMENTATION-STATIC] HTML is served only for documentation and static assets** — HTML is served only for the documentation interface and static assets, never for errors.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/app/filters/global-exception/**`, `src/infrastructure/api/server/**` · Src: [17], [19]

## 4. Rate limiting and abuse prevention

- **[SEC-SERVER-JAVASCRIPT-DATABASE-QUERY-ABSENCE] No server-side JavaScript runs inside database queries** — No persistence filter, update or aggregation pipeline uses a server-side JavaScript operator, so request data can never execute inside the database.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/**`, `src/shared/infrastructure/persistence/**` · Src: [7], [14], [3]
- **[SEC-REQUEST-TIMEOUT-LIMITS-EXPLICIT] Request limits and timeouts are explicit or recorded** — Request body limit and request or connection timeouts are either configured explicitly for an internet-facing API or recorded as deliberate reliance on the adapter defaults in the operations guide, the documented default sizes being the reference.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/server.ts`, `docs/operations.md` · Src: [19], project: docs/operations.md
- **[SEC-THROTTLED-RESPONSE-429-CONTRACT] Throttled responses return the documented 429 contract** — A throttled request returns HTTP 429 with Retry-After in seconds and the shared error envelope, never a 500, an empty body or a silent drop.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/server/**`, `src/app/filters/global-exception/**` · Src: [23], [2]

## 5. Secrets and configuration

- **[SEC-CONFIG-ACCESS-PLAINTEXT-SECRET-EXCLUSION] Configuration access never returns plaintext secrets** — The application configuration surface exposes only non-secret configuration through public accessors; plaintext API keys are never returned by a public accessor, DTO, controller or mapper.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/providers/**`, `src/infrastructure/api/config/types/**` · Src: [4], project: docs/security.md
- **[SEC-API-METADATA-CONFIGURATION-EXPOSURE-ABSENCE] API description and metadata expose no configuration** — The generated API description and the root metadata endpoint expose no environment values, secret names, database host or name, internal server URL, stack trace or example credential; the API-key scheme is documented by header name only, and only documented public metadata and declared response fields are present.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `src/app/controllers/**`, `src/app/providers/**`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [11], [12], [2], project: docs/security.md

## 6. Swagger and documentation exposure

- **[SEC-PRODUCTION-API-DOCS-PUBLIC-ACCESS-RESTRICTION] API documentation is not publicly reachable in production** — Production exposure of the API documentation matches the documented security decision — disabled or restricted to the admin API key — while outside production it may remain open.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `env/.env.example` · Src: [11], [12], project: docs/security.md

## 7. Error handling and information leakage

- **[SEC-ERROR-BODY-CURATED-FIELDS-ONLY] Error bodies expose only curated fields** — Error bodies never contain stack traces, database or persistence-layer error text, file paths, query fragments, key material or raw infrastructure exception messages; only curated domain messages, HTTP labels, validation details and derived error codes are exposed.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/shared/infrastructure/http/errors/**` · Src: [21], [22], project: docs/api-contract.md, project: docs/security.md §Error handling
- **[SEC-GLOBAL-EXCEPTION-FILTER-HTTP-ERROR] One global exception filter composes every HTTP error** — Every controller, use-case and repository error is composed into an HTTP error at one global catch-all boundary.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/app/app.module.ts` · Src: [21], project: docs/architecture.md
- **[SEC-DOMAIN-ERROR-CLIENT-ACTIONABLE-STATUS-MAPPING] Domain errors map only to client-actionable statuses** — The domain-error mapping table maps only client-actionable errors; every other domain error falls through to HTTP 500 with a recorded one-line justification.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/*/domain/errors/**` · Src: [21], project: docs/architecture.md
- **[SEC-ERROR-CODE-CLASS-NAME-DERIVATION] Error codes derive from class names only** — Each response error code is the kebab-case error class name without the error suffix and never interpolates a message, identifier, user input, query, environment value or secret.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/shared/infrastructure/http/errors/**` · Src: [24], project: docs/security.md

## 8. Security logging

- **[SEC-STRUCTURED-LOGGING-BOOTSTRAP-INSTALL] Structured logging is installed at bootstrap** — Structured JSON logging is installed at startup with buffered boot logs; production emits JSON while non-production may pretty-print, and boot and request logs share one pipeline.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/app/helpers/**`, `src/app/app.module.ts`, `src/infrastructure/api/server/server.ts` · Src: [25], [26]

## Sources

[1] OWASP ASVS 5.0 V4 API and Web Service — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x13-V4-API-and-Web-Service.md (fetched 2026-11-04; ASVS 5.0.0)
[2] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html (fetched 2026-11-04)
[3] OWASP Node.js Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html (fetched 2026-11-04)
[4] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (fetched 2026-11-04)
[5] OWASP Authorization Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html (fetched 2026-11-04)
[6] OWASP Authentication Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html (fetched 2026-11-04)
[7] OWASP Injection Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_Cheat_Sheet.html (fetched 2026-11-04)
[8] NestJS Authentication — https://docs.nestjs.com/security/authentication (fetched 2026-11-04; NestJS 12 docs)
[9] NestJS Authorization — https://docs.nestjs.com/security/authorization (fetched 2026-11-04; NestJS 12 docs)
[10] NestJS CORS — https://docs.nestjs.com/security/cors (fetched 2026-11-04; NestJS 12 docs)
[11] NestJS OpenAPI Introduction — https://docs.nestjs.com/openapi/introduction (fetched 2026-11-04; NestJS 12 docs)
[12] NestJS OpenAPI Security — https://docs.nestjs.com/openapi/security (fetched 2026-11-04; NestJS 12 docs)
[13] NestJS MongoDB — https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04; NestJS 12 docs)
[14] Mongoose Validation — https://mongoosejs.com/docs/validation.html (fetched 2026-11-04; Mongoose 9.11.4)
[15] Node.js crypto `timingSafeEqual` — https://nodejs.org/api/crypto.html#cryptotimingsafeequala-b (fetched 2026-11-04; Node.js 26.13.0)
[16] Node.js `process.env` — https://nodejs.org/api/process.html#processenv (fetched 2026-11-04; Node.js 26.13.0)
[17] OWASP HTTP Security Response Headers Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html (fetched 2026-11-04)
[18] NestJS Helmet — https://docs.nestjs.com/security/helmet (fetched 2026-11-04; NestJS 12 docs)
[19] Fastify Server Reference (bodyLimit, trustProxy, request limits) — https://fastify.dev/docs/latest/Reference/Server/ (fetched 2026-11-04; Fastify 5.12.8)
[20] Fastify Recommendations — https://fastify.dev/docs/latest/Guides/Recommendations/ (fetched 2026-11-04; Fastify 5.12.8)
[21] NestJS — Exception filters: https://docs.nestjs.com/exception-filters (fetched 2026-11-04)
[22] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[23] NestJS Rate Limiting — https://docs.nestjs.com/security/rate-limiting (fetched 2026-11-04; NestJS 12 docs)
[24] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html (fetched 2026-11-04)
[25] nestjs-pino — https://github.com/iamolegga/nestjs-pino (fetched 2026-11-04; nestjs-pino 5.3.1)
[26] pino Redaction — https://github.com/pinojs/pino/blob/main/docs/redaction.md (fetched 2026-11-04; pino 10.3.1)
