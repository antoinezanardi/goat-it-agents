# SEC — Application security

Security of the running Goat It API across authentication and authorization, input validation and injection resistance, response hardening, abuse controls, secret and configuration handling, error and log leakage, vulnerability disclosure and documentation exposure. The bar is the professional standard for a server-to-server API consumed by the first-party game; browser-only controls such as CSP nonces, cookie flags and DOM sinks belong to the web clients. Known limitations recorded in the mapped decision documents are binding audit decisions: a conformance check whose criterion is exactly one of them is `DECIDED` (cite the decision doc line), never `FAIL`; a `Target: reach` check whose criterion matches one of them is `GAP`, never `DECIDED` and never `PASS`. A check that demands a control outside those documented limitations is evaluated normally.

**Decision doc:** `docs/security.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** dependency vulnerabilities, Renovate, `.env*` in git → SUP · workflows and CI governance → CICD · Docker image secrets, base image and non-root user → PLAT · error-tracking PII → PRIV · timeouts, retries, cancellation → REL · alerting and log shipping → OPS · Mongo schema and persistence validation → DATA

## Contents

- [1. Authentication and authorization](#1-authentication-and-authorization)
- [2. Input validation and injection](#2-input-validation-and-injection)
- [3. HTTP security headers and response hardening](#3-http-security-headers-and-response-hardening)
- [4. Rate limiting and abuse prevention](#4-rate-limiting-and-abuse-prevention)
- [5. Secrets and configuration](#5-secrets-and-configuration)
- [6. Error handling and information leakage](#6-error-handling-and-information-leakage)
- [7. Security logging](#7-security-logging)
- [8. Vulnerability disclosure](#8-vulnerability-disclosure)
- [9. Swagger and documentation exposure](#9-swagger-and-documentation-exposure)
- [Sources](#sources)

## 1. Authentication and authorization

- **[SEC-01] Every business route is guarded by the audience API key** — Every non-public endpoint requires exactly one valid API key matching its audience; only endpoints documented as public are reachable without a key.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**`, `src/infrastructure/api/auth/providers/**` · Src: [11], [19], [2], project: docs/security.md
- **[SEC-02] API keys are compared in constant time** — Incoming keys are compared against the stored digest in constant time without plaintext comparison; byte lengths are compared first and no direct equality or buffer comparison touches key material (verified: node:crypto 26.13.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/auth/helpers/**`, `src/infrastructure/api/auth/providers/**` · Src: [12], [37], project: docs/security.md
- **[SEC-03] Missing and invalid keys return the same 401 envelope** — Missing and invalid API-key credentials return the same HTTP 401 error envelope with no expected hash, key length, prefix or comparison detail; authentication failures never return 403 or 500.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/auth/helpers/**`, `src/infrastructure/api/auth/errors/**` · Src: [12], [18]
- **[SEC-04] The API key is accepted only from its dedicated header** — The documented dedicated request header is the only accepted credential source; no query parameter, cookie, request body or other header supplies an API key.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/auth/**` · Src: [5], project: docs/security.md
- **[SEC-05] Admin and game keys are not interchangeable** — Each audience accepts only its own documented API key and rejects a key of the other audience with HTTP 401, and startup rejects equal key values so the two audiences cannot collapse.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `src/infrastructure/api/auth/providers/**`, `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**` · Src: [11], [19], [2], project: docs/security.md
- **[SEC-06] API key material has enforced minimum lengths** — Configuration validation rejects secret values below the documented minimum lengths before startup, aborting rather than running with an undersized secret.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/config/schemas/**`, `src/infrastructure/api/auth/constants/**` · Src: [8], [25], project: docs/security.md
- **[SEC-07] Plaintext keys do not survive boot** — After startup completes, plaintext API-key values and their hashing secret are removed from the process environment so later code and child processes cannot read them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/providers/**` · Src: [38], [8], project: docs/security.md
- **[SEC-08] Credential hashing is scoped to API keys** — Credential hashing is used only for API keys; no password, passphrase or interactive user credential is stored or hashed by the API.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/auth/helpers/**` · Src: [12], [8]
- **[SEC-09] Route namespaces match guard audiences** — Every admin-guarded endpoint is mounted under the documented admin namespace and every game-guarded endpoint outside it, so route prefixes and guard audiences cannot diverge from the documented contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**`, `src/shared/infrastructure/http/controllers/**` · Src: [19], project: docs/architecture.md

## 2. Input validation and injection

- **[SEC-10] All request payloads are schema-validated before use** — A global validation boundary parses every request body and query DTO against its schema before a handler or use case sees it, and every path identifier is validated for its expected identifier type (verified: nestjs-zod 5.5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/contexts/question/application/dto/**`, `src/contexts/question-theme/application/dto/**`, `src/shared/infrastructure/http/pipes/**` · Src: [23], [32], project: docs/architecture.md
- **[SEC-11] Request schemas strip or reject unknown keys** — Every request shape is declared so unknown keys are stripped or rejected; no request schema forwards unknown keys to a use case or persistence write (verified: zod 4.6.7).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/application/dto/**`, `src/shared/application/dto/**` · Src: [33], [1], project: docs/security.md
- **[SEC-12] Response schemas are strict** — Every response shape serializes only declared fields, so a field added to an entity later cannot be exposed unless the response contract declares it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/application/dto/**`, `src/shared/application/dto/**` · Src: [33], [32], project: docs/architecture.md
- **[SEC-13] Input sizes and collection counts are bounded** — Every string, array and numeric request field has an explicit bound sourced from the documented domain or request limits.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question/domain/constants/**`, `src/shared/application/dto/zod/**` · Src: [1], [2], project: docs/security.md
- **[SEC-14] Path identifiers are validated before persistence** — Every path identifier parameter is validated for its expected identifier type before any persistence query is built; a missing, non-string or malformed identifier returns HTTP 400.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/pipes/**`, `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**` · Src: [23], [29], [36]
- **[SEC-15] Validation failures return 400, never 500** — A validation failure returns HTTP 400 with the documented validation error envelope and details, never falling through to the generic 500 path.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/app/app.module.ts` · Src: [24], [32], project: docs/security.md
- **[SEC-16] Repeated query parameters are handled explicitly** — Each query parameter is declared as a scalar or an explicit array; a repeated parameter either fails validation with HTTP 400 or is handled as an array, never reaching application logic as an unexpected value (verified: fastify 5.12.8).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/application/dto/**`, `src/shared/application/dto/**` · Src: [30], [33]
- **[SEC-17] Database queries cannot receive request operators** — Request data reaches persistence only as validated scalar values or identifiers; no request-supplied key is interpreted as a query operator in a filter, update or aggregation pipeline.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/**`, `src/contexts/*/application/mappers/**`, `src/shared/application/dto/**` · Src: [13], [29], [36]
- **[SEC-18] Stored and returned URLs use an HTTP/HTTPS allowlist** — Every URL stored or returned by the API is validated against the documented HTTP/HTTPS protocol allowlist, rejecting other URL schemes.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/zod/**`, `src/contexts/question/application/dto/**` · Src: [33], [17], project: docs/security.md
- **[SEC-19] Request data cannot pollute prototypes or configuration** — Request bodies are consumed only as validated values and never deep-merged into configuration or prototype objects; dynamic-key maps cannot alter the prototype chain.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/**`, `src/shared/application/**`, `src/infrastructure/api/config/**` · Src: [16], [6]

## 3. HTTP security headers and response hardening

- **[SEC-20] Baseline security headers are sent on every response** — Every HTTP response, including error and non-JSON responses, carries the documented baseline security headers with their documented values.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/app/app.module.ts` · Src: [7], [20], project: docs/security.md
- **[SEC-21] HSTS is scoped to HTTPS and reviewed** — Strict-Transport-Security is sent only on HTTPS responses with the documented minimum max-age; includeSubDomains and preload are present only when every subdomain is HTTPS-only and the domain is submitted to the preload list, otherwise the omission is documented.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**` · Src: [7], project: docs/security.md
- **[SEC-22] JSON responses declare an explicit content type** — Every JSON response declares application/json with UTF-8 charset; HTML is served only for the documentation interface and static assets, never for errors.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/app/filters/global-exception/**`, `src/infrastructure/api/server/**` · Src: [7], [30]
- **[SEC-23] CORS wildcard never combines with credentials or the credential header** — The configured CORS origin is either an explicit HTTPS allowlist or the documented wildcard default; a wildcard is used only while credentials are disabled and the credential header is absent from allowed headers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/cors/**`, `src/infrastructure/api/config/validators/**`, `env/.env.example` · Src: [21], project: docs/security.md
- **[SEC-24] CORS does not expose the API-key header** — The API-key credential header is absent from Access-Control-Allow-Headers; only the documented allowed headers are advertised, and a preflight response never reflects an arbitrary requested header.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/cors/**` · Src: [21], project: docs/security.md
- **[SEC-25] Sensitive responses are not cacheable** — Health, authentication-failure, validation-error and documentation-interface responses set Cache-Control: no-store, and no authenticated JSON response is stored by a shared cache.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/health/**`, `src/app/filters/global-exception/**`, `src/infrastructure/api/server/swagger/**` · Src: [7], project: docs/operations.md

## 4. Rate limiting and abuse prevention

- **[SEC-26] Every business route is rate limited** — Every business endpoint enforces an explicit request-rate window and budget configured through validated integer settings, and no business endpoint is exempt; a documented absence is a GAP, not a pass.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Target: reach · Severity: high · Look: `src/infrastructure/api/server/**`, `src/app/app.module.ts`, `env/.env.example` · Src: [22], [10], project: docs/security.md
- **[SEC-27] Throttled responses return the documented 429 contract** — A throttled request returns HTTP 429 with Retry-After in seconds and the shared error envelope, never a 500, an empty body or a silent drop.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/server/**`, `src/app/filters/global-exception/**` · Src: [22], [5]
- **[SEC-28] Client-IP trust is explicit** — When the limiter keys on client IP, proxy trust is disabled by default; when proxy trust is enabled the deployment documents that the reverse proxy overwrites X-Forwarded-For, and an unresolvable client IP is limited under a shared fallback key rather than exempted (verified: fastify 5.12.8).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**` · Src: [30], [10], project: docs/security.md
- **[SEC-29] Request bodies have an explicit size limit** — Body-bearing routes enforce the documented request-body size limit and reject an oversized payload with HTTP 413 before buffering it, rather than relying only on a framework default (verified: fastify 5.12.8).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/server/**`, `src/app/app.module.ts` · Src: [30], [10], [31], project: docs/security.md
- **[SEC-30] Body-bearing routes accept JSON only** — Only application/json is accepted on body-bearing methods; form-encoded, multipart and text bodies receive HTTP 415, and no route parses a content type it does not consume.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [30], [5], [31]
- **[SEC-31] No server-side JavaScript runs inside database queries** — No persistence filter, update or aggregation pipeline uses a server-side JavaScript operator, so request data can never execute inside the database.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/**`, `src/shared/infrastructure/persistence/**` · Src: [13], [36], [6]
- **[SEC-32] Patterns applied to request data avoid catastrophic backtracking** — Every regular expression applied to request data has no nested or overlapping quantifiers and runs on length-bounded input, and user input is never compiled into a regular expression at runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/validators/**`, `src/shared/application/dto/zod/**`, `src/contexts/*/application/dto/zod/**` · Src: [10], [6]

## 5. Secrets and configuration

- **[SEC-33] Missing secrets abort startup; configuration has documented defaults** — Every secret variable has no default so a missing or too-short value aborts startup; every other schema-backed variable is validated and falls back to its documented default.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/schemas/**`, `src/infrastructure/api/config/helpers/**`, `src/infrastructure/api/config/config.module.ts` · Src: [25], [33], [3], project: docs/security.md
- **[SEC-34] Secrets have no defaults** — Every secret variable has no default in the schema, constants or tracked environment template; startup fails when it is absent rather than falling back to a known value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/schemas/**`, `src/infrastructure/api/config/constants/**`, `env/.env.example` · Src: [8], project: docs/security.md
- **[SEC-35] Configuration access never returns plaintext secrets** — The application configuration surface exposes only non-secret configuration through public accessors; plaintext API keys are never returned by a public accessor, DTO, controller or mapper.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/providers/**`, `src/infrastructure/api/config/types/**` · Src: [8], project: docs/security.md
- **[SEC-36] Every production build runs the secret scan** — The secret scan of built output runs after every production build in CI and in the container build stage, and a non-zero exit fails the build.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/build/**`, `Dockerfile`, `scripts/checks/secrets/check-secrets-in-built-output.sh`, `package.json` · Src: [8], project: docs/security.md
- **[SEC-37] Built output contains no monitored secret value** — After a production build, the built output contains no value of any environment variable matching the documented secret-name patterns, and the scan exits 0.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [8], project: docs/security.md
- **[SEC-38] Configuration validation errors never echo values** — A failed environment validation aborts startup with a message that names the variable and the failed rule, never the submitted value, a parsed configuration dump or another variable's value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/helpers/**`, `src/infrastructure/api/config/schemas/**` · Src: [9], project: docs/security.md
- **[SEC-39] API description and metadata expose no configuration** — The generated API description and the root metadata endpoint expose no environment values, secret names, database host or name, internal server URL, stack trace or example credential; only documented public metadata and declared response fields are present.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `src/app/controllers/**`, `src/app/providers/**` · Src: [26], project: docs/security.md
- **[SEC-40] Health output is minimal** — The health endpoint exposes only the documented minimal status payload and Cache-Control: no-store; it contains no connection string, environment name, version, error detail, stack trace or internal URL.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**` · Src: [28], project: docs/operations.md

## 6. Error handling and information leakage

- **[SEC-41] One global exception filter composes every HTTP error** — Every controller, use-case and repository error is composed into an HTTP error at one global catch-all boundary.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/app/app.module.ts` · Src: [24], project: docs/architecture.md
- **[SEC-42] Unexpected errors return a generic 500** — Any non-HTTP, non-mapped error returns HTTP 500 with the documented generic server-error body and no stack, file path, dependency name, query or original message (verified: @nestjs/common 12.3.2).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**` · Src: [24], [9], project: docs/security.md
- **[SEC-43] Domain errors map only to client-actionable statuses** — The domain-error mapping table maps only client-actionable errors; every other domain error falls through to HTTP 500 with a recorded one-line justification.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/*/domain/errors/**` · Src: [24], project: docs/architecture.md
- **[SEC-44] Error codes derive from class names only** — Each response error code is the kebab-case error class name without the error suffix and never interpolates a message, identifier, user input, query, environment value or secret.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/shared/infrastructure/http/errors/**` · Src: [9], project: docs/security.md
- **[SEC-45] Production 404 and 500 responses leak no internals** — On the production build, an unknown path and a forced HTTP 500 return no stack trace, source file path, framework or runtime version, environment name, request header or database detail.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Look: `tests/acceptance/features/**` · Src: [9], project: docs/security.md
- **[SEC-46] Every error response matches the shared error shape** — Every error response conforms to the documented shared API error shape carrying only its declared fields; no ad-hoc error object, upstream body or raw exception is serialized.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/shared/application/dto/**` · Src: [9], project: docs/architecture.md

## 7. Security logging

- **[SEC-47] Structured logging is installed at bootstrap** — Structured JSON logging is installed at startup with buffered boot logs; production emits JSON while non-production may pretty-print, and boot and request logs share one pipeline.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/app/helpers/**`, `src/app/app.module.ts`, `src/infrastructure/api/server/server.ts` · Src: [35], [34]
- **[SEC-48] Logs never carry request bodies, headers or API keys** — No log call serializes a request body, request headers, cookies, an API-key credential, an Authorization header or an environment value; log records carry only the documented non-sensitive request metadata and error summary.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/helpers/**`, `src/app/filters/global-exception/**`, `src/infrastructure/api/auth/**`, `src/infrastructure/api/server/**` · Src: [14], [8], project: docs/security.md
- **[SEC-49] Logger redaction covers credential paths** — All credential-bearing field paths, including authorization, cookie, token and API-key fields, are redacted at top level and under request headers (verified: pino 10.3.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/helpers/**` · Src: [34], [14]
- **[SEC-50] Security-relevant events are logged** — Every documented security-relevant event emits a structured record with a stable name, status and route, sampled or aggregated when noisy and containing no secret.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/auth/**`, `src/app/filters/global-exception/**`, `src/infrastructure/api/server/**` · Src: [14], [4], project: docs/security.md

## 8. Vulnerability disclosure

- **[SEC-51] Security policy names versions, channel and response time** — The repository publishes a security policy that names the supported versions, the GitHub private vulnerability reporting channel and the expected response time.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Src: [40], [15], project: docs/security.md
- **[SEC-52] Private vulnerability reporting is enabled** — The repository's private vulnerability reporting setting is enabled, and external reporters can open a private advisory.
  Evidence: `command` · Diff: ✗ · Severity: low · Src: [39]
- **[SEC-53] Sensitive findings are triaged as private draft advisories** — Every sensitive finding is filed as a private draft security advisory or through the maintainer's explicitly chosen private channel, non-sensitive findings go to public issues carrying the audit label, the report records the advisory identifier and URL, and no exploitable detail appears in any public artifact before remediation.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [41], project: docs/security.md

## 9. Swagger and documentation exposure

- **[SEC-54] API documentation is not publicly reachable in production** — Production exposure of the API documentation matches the documented security decision — disabled or restricted to the admin API key — while outside production it may remain open.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `env/.env.example` · Src: [26], [27], project: docs/security.md
- **[SEC-55] API description output contains no secrets or internal hosts** — The generated API description contains no API key value, hashing secret, database name or host, internal server URL or example credential; the API-key scheme is documented by header name only.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [27], [5], project: docs/security.md

## Sources

[1] OWASP ASVS 5.0 V2 Validation and Business Logic — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md (fetched 2026-11-04; ASVS 5.0.0)
[2] OWASP ASVS 5.0 V4 API and Web Service — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x13-V4-API-and-Web-Service.md (fetched 2026-11-04; ASVS 5.0.0)
[3] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md (fetched 2026-11-04; ASVS 5.0.0)
[4] OWASP ASVS 5.0 V16 Security Logging and Error Handling — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md (fetched 2026-11-04; ASVS 5.0.0)
[5] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html (fetched 2026-11-04)
[6] OWASP Node.js Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html (fetched 2026-11-04)
[7] OWASP HTTP Security Response Headers Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html (fetched 2026-11-04)
[8] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (fetched 2026-11-04)
[9] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html (fetched 2026-11-04)
[10] OWASP Denial of Service Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html (fetched 2026-11-04)
[11] OWASP Authorization Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html (fetched 2026-11-04)
[12] OWASP Authentication Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html (fetched 2026-11-04)
[13] OWASP Injection Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_Cheat_Sheet.html (fetched 2026-11-04)
[14] OWASP Logging Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (fetched 2026-11-04)
[15] OWASP Vulnerability Disclosure Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html (fetched 2026-11-04)
[16] OWASP Prototype Pollution Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html (fetched 2026-11-04)
[17] OWASP API Security Top 10 2023 — https://owasp.org/API-Security/editions/2023/en/0x11-t10/ (fetched 2026-11-04)
[18] NestJS Authentication — https://docs.nestjs.com/security/authentication (fetched 2026-11-04; NestJS 12 docs)
[19] NestJS Authorization — https://docs.nestjs.com/security/authorization (fetched 2026-11-04; NestJS 12 docs)
[20] NestJS Helmet — https://docs.nestjs.com/security/helmet (fetched 2026-11-04; NestJS 12 docs)
[21] NestJS CORS — https://docs.nestjs.com/security/cors (fetched 2026-11-04; NestJS 12 docs)
[22] NestJS Rate Limiting — https://docs.nestjs.com/security/rate-limiting (fetched 2026-11-04; NestJS 12 docs)
[23] NestJS Validation — https://docs.nestjs.com/techniques/validation (fetched 2026-11-04; NestJS 12 docs)
[24] NestJS Exception Filters — https://docs.nestjs.com/exception-filters (fetched 2026-11-04; NestJS 12 docs)
[25] NestJS Configuration — https://docs.nestjs.com/configuration (fetched 2026-11-04; NestJS 12 docs)
[26] NestJS OpenAPI Introduction — https://docs.nestjs.com/openapi/introduction (fetched 2026-11-04; NestJS 12 docs)
[27] NestJS OpenAPI Security — https://docs.nestjs.com/openapi/security (fetched 2026-11-04; NestJS 12 docs)
[28] NestJS Terminus Health Checks — https://docs.nestjs.com/recipes/terminus (fetched 2026-11-04; NestJS 12 docs)
[29] NestJS MongoDB — https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04; NestJS 12 docs)
[30] Fastify Server Reference (bodyLimit, trustProxy, request limits) — https://fastify.dev/docs/latest/Reference/Server/ (fetched 2026-11-04; Fastify 5.12.8)
[31] Fastify Recommendations — https://fastify.dev/docs/latest/Guides/Recommendations/ (fetched 2026-11-04; Fastify 5.12.8)
[32] nestjs-zod README and ZodValidationPipe — https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04; nestjs-zod 5.5.0)
[33] Zod API Reference (objects, unknown keys, URL schema) — https://zod.dev/api (fetched 2026-11-04; zod 4.6.7)
[34] pino Redaction — https://github.com/pinojs/pino/blob/main/docs/redaction.md (fetched 2026-11-04; pino 10.3.1)
[35] nestjs-pino — https://github.com/iamolegga/nestjs-pino (fetched 2026-11-04; nestjs-pino 5.3.1)
[36] Mongoose Validation — https://mongoosejs.com/docs/validation.html (fetched 2026-11-04; Mongoose 9.11.4)
[37] Node.js crypto `timingSafeEqual` — https://nodejs.org/api/crypto.html#cryptotimingsafeequala-b (fetched 2026-11-04; Node.js 26.13.0)
[38] Node.js `process.env` — https://nodejs.org/api/process.html#processenv (fetched 2026-11-04; Node.js 26.13.0)
[39] GitHub REST API: Check private vulnerability reporting — https://docs.github.com/en/rest/repos/repos#check-if-private-vulnerability-reporting-is-enabled-for-a-repository (fetched 2026-11-04)
[40] GitHub Docs: Privately reporting a security vulnerability — https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability (fetched 2026-11-04)
[41] GitHub Docs: About repository security advisories — https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/about-repository-security-advisories (fetched 2026-11-04)
