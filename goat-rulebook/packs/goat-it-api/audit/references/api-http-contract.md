# API — HTTP contract, OpenAPI, versioning, errors

The HTTP contract of the Goat It API: route inventory and REST semantics, the documented request contracts for the game and admin audiences, strict response shapes, the unified error envelope with its documented domain mappings and derived error codes, the generated API description and its exposure policy, the documented compatibility posture that stands in place of prefix or URI versioning, the runnable client collection, and the executable contract suites. Checks verify that the implementation matches the documented contract and that the documented Known limitations are the only divergences.

**Decision doc:** `docs/api-contract.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** input-validation attack surface and authentication → SEC · schema shapes and indexes → DATA · domain invariants → LOGIC · query performance and pagination tuning → PERF

## Contents

- [1. Route design and inventory](#1-route-design-and-inventory)
- [2. Request contracts](#2-request-contracts)
- [3. Response contracts](#3-response-contracts)
- [4. Error contract](#4-error-contract)
- [5. OpenAPI and Swagger](#5-openapi-and-swagger)
- [6. Versioning and compatibility](#6-versioning-and-compatibility)
- [7. Client tooling](#7-client-tooling)
- [8. Contract testing](#8-contract-testing)
- [9. Response shapes](#9-response-shapes)
- [Sources](#sources)

## 1. Route design and inventory

- **[API-ROUTE-PREFIX-DECLARATION-AUDIENCE-NAMESPACE] Route prefixes have one declaration and one audience namespace** — Route prefixes have a single declaration with no repeated literal, administrative resources stay under the documented admin namespace, and game resources stay outside it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [1], project: docs/api-contract.md
- **[API-REST-RESOURCE-NAMING-METHOD-SEMANTICS] REST resource naming and method semantics** — Resource segments follow the documented plural kebab-case naming and never duplicate the HTTP method; the documented action and read subresources are the only exceptions, and method and status semantics follow the documented REST contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [1], [7], project: docs/api-contract.md
- **[API-ROUTE-INVENTORY-MATCHES-CONTRACT] Route inventory matches the documented contract exactly** — Every route compiled into the application appears exactly once in the documented route inventory with the same method, path, controller, audience, authentication and success status, every inventory entry resolves to a compiled route, and adding, moving or removing a route updates the inventory and its authentication column in the same change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**`, `docs/*.md`, `src/**/*.controller.ts` · Src: [1], [14], project: docs/api-contract.md
- **[API-ARCHIVE-DOCUMENTED-ACTION-CONTRACT] Archive follows the documented action contract** — Archiving uses the documented action-subresource contract and returns the archived resource with the documented success status; no destructive delete route exists outside the documented contract.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/**/infrastructure/http/controllers/**` · Src: [1], [7], project: docs/api-contract.md

## 2. Request contracts

- **[API-LIMIT-SEMANTICS-DOCUMENTED-CONTRACT] Limit semantics follow the documented contract** — Every list endpoint applies the documented limit contract through one shared definition, and no pagination parameter exists outside the documented contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/limit/**`, `src/contexts/**/application/dto/**`, `src/shared/domain/types/find/**`, `src/shared/application/mappers/find-all-query-dto/**`, `src/contexts/question/application/dto/**`, `src/contexts/question-theme/application/dto/**` · Src: [10], [13], project: docs/api-contract.md, project: docs/performance.md
- **[API-SORT-CONTRACT-CONSTRAINED-AUDIENCE] Sort contract is constrained per audience** — Only the documented sort-field and sort-direction parameters are accepted; sort direction allows only the documented directions, sort field is restricted to the documented per-audience allowlist, and each resource's default field and direction match the documented query contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/sort/**`, `src/contexts/**/application/dto/**`, `src/contexts/**/domain/constants/**` · Src: [10], project: docs/api-contract.md
- **[API-QUESTION-FILTER-NAMES-BOUNDS] Question filter contract has explicit names and bounds** — The public question filter contract accepts only the documented filter names and enforces the documented bound and uniqueness rule for each.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question/application/dto/zod/validators/**` · Src: [10], project: docs/api-contract.md
- **[API-RANDOM-SEARCH-BODY-BOUNDED] Random-search body is bounded** — The random-search body accepts only the documented filters, each with the documented bound and uniqueness rule.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/dto/find-random-questions-body/**`, `src/contexts/question/application/dto/zod/validators/**` · Src: [10], project: docs/api-contract.md
- **[API-THEME-QUERY-NARROWER-QUESTION-CONTRACT] Theme query contract stays narrower than the question contract** — The theme list accepts only the documented query keys, the admin variant adds only the documented administrative filters, and no question-only filter is accepted on a theme route.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/dto/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [10], project: docs/api-contract.md
- **[API-LOCALIZATION-INPUT-VALIDATED-ROUTES] Localization input is validated on every route** — Every route validates localization input according to the documented `Accept-Language` parsing contract, and an invalid locale returns HTTP 400 before the handler runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**`, `src/shared/domain/value-objects/locale/**` · Src: [7], project: docs/api-contract.md, project: docs/i18n.md

## 3. Response contracts

- **[API-PUBLIC-ADMIN-RESPONSE-VARIANTS-DISTINCT] Public and admin response variants stay distinct** — Game and admin responses use distinct documented DTO shapes selected per audience: game responses expose resolved localized values only and admin responses expose the documented per-locale records and administrative fields, with neither exposing the other audience's fields.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/contracts/dto/**`, `src/contexts/**/application/mappers/**` · Src: [10], project: docs/api-contract.md
- **[API-SUCCESS-STATUS-EXPLICIT-CORRECT] Success status codes are explicit and correct** — Every route declares its success status explicitly according to the documented method semantics and success-status contract, never relying on a framework default, and no resource-returning route returns HTTP 204.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [5], [7], project: docs/api-contract.md
- **[API-RESPONSES-DOCUMENTED-ENVELOPE] Responses use the documented envelope** — List and single-resource endpoints use the documented response envelope and media type for every success response.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/shared/infrastructure/http/**` · Src: [7], project: docs/api-contract.md
- **[API-LIST-ELEMENT-SINGLE-RESOURCE-SHAPE] A list element has the single-resource shape** — For a given audience, the element type of a list response is exactly the single-resource response type — same fields, localization and nullability — so a client parses both with one contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [10], project: docs/api-contract.md
- **[API-CORS-DOCUMENTED-BROWSER-COMPATIBILITY] CORS matches the documented browser compatibility policy** — CORS advertises only the documented browser request headers and methods, and browser API-key authentication follows the documented compatibility decision.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/cors/**`, `src/infrastructure/api/auth/constants/**` · Src: [7], project: docs/api-contract.md

## 4. Error contract

- **[API-HTTP-EXCEPTIONS-PASS-UNCHANGED] HTTP exceptions pass through unchanged** — Authentication, validation, localization and health HTTP exceptions keep their original status and body; the global error composition never wraps, relabels or downgrades a thrown HTTP exception.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/infrastructure/api/auth/**`, `src/shared/infrastructure/http/pipes/**` · Src: [2], project: docs/api-contract.md
- **[API-DOMAIN-ERROR-MAPPING-TABLE] Domain errors map to the documented 4xx table** — Each domain error class maps to exactly one documented client-actionable status with the documented body shape, or intentionally falls through to HTTP 500 with a one-line justification recorded in the documentation and locked by tests; no class is unclassified or mapped twice, and every new domain error is classified in the same change.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/contexts/**/domain/errors/**`, `src/contexts/question/domain/errors/**`, `src/contexts/question-theme/domain/errors/**`, `src/contexts/*/domain/errors/**` · Src: [2], [11], project: docs/api-contract.md, project: docs/architecture.md §7.4, project: AGENTS.md
- **[API-ERROR-CODES-CLASS-NAME-DERIVED] Error codes derive stably and uniquely from class names** — Every mapped domain error exposes a deterministic error code derived solely from its class name by stripping the error suffix and kebab-casing the remainder, never hand-written or interpolating a message, identifier, input, environment value or secret; each mapped class yields a unique code and the derivation is covered by tests.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/shared/infrastructure/http/errors/helpers/**`, `src/shared/infrastructure/http/errors/**` · Src: [2], [12], project: docs/api-contract.md, project: docs/architecture.md §7.4, project: docs/security.md
- **[API-WRITE-READBACK-ERRORS-UNMAPPED] Write/read-back errors stay intentionally unmapped** — Every write/read-back error class is absent from the error mapping table and its HTTP 500 outcome is locked by automated tests, matching the documented class list.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/question/domain/errors/**` · Src: [2], project: docs/architecture.md §7.4, project: docs/domain-logic.md
- **[API-ERROR-STATUS-CONTENT-TYPE-CONSISTENT] Error status and content type are internally consistent** — Every error response is application/json with a numeric status code equal to the HTTP status line; no route returns an error payload with HTTP 200 and no API error is rendered as HTML.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/infrastructure/api/server/**` · Src: [2], [7]

## 5. OpenAPI and Swagger

- **[API-DOCS-UI-OUTSIDE-PRODUCTION] The API documentation UI is served outside production** — Outside production, the generated API description is built and the API documentation UI answers HTTP 200 over real HTTP; production availability follows the documented exposure policy.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `tests/acceptance/features/app/docs/**` · Src: [4], project: docs/api-contract.md
- **[API-OPERATION-SUMMARY-DESCRIPTION-TAG] Every operation has a summary, a description and a tag** — Each route declares a non-empty summary, a non-empty description and at least one tag from the documented shared tag set; no route is left with framework-generated default metadata.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/server/swagger/constants/**` · Src: [4], project: docs/api-contract.md
- **[API-SUCCESS-RESPONSE-GENERATED-RUNTIME-SCHEMAS] Success responses are generated from the runtime schemas** — Every route declares its success response from the same schema DTO wrapper used at runtime, so the generated API description schema and the runtime serializer cannot drift apart.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [4], [5], project: docs/api-contract.md, project: docs/architecture.md §7.1
- **[API-KEY-SECURITY-SCHEME-DECLARED] The API-key security scheme is declared** — The generated API description declares the API-key security scheme for the documented credential header, every authenticated operation references it, and public operations declare an empty security requirement.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `src/infrastructure/api/auth/**` · Src: [4], [6], project: docs/api-contract.md
- **[API-ERROR-RESPONSES-DOCUMENTED-OPERATIONS] Error responses are documented per operation** — Each operation documents its documented 4xx and 5xx error responses with the shared error envelope, including the health route's 503, so validation, authentication and domain error statuses are discoverable from the generated description.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/infrastructure/api/health/controllers/**`, `src/shared/application/dto/api-response-exception/**` · Src: [4], [6], project: docs/api-contract.md

## 6. Versioning and compatibility

- **[API-CONTRACT-CHANGES-CLASSIFIED-BEFORE-SHIPPING] Contract changes are classified before shipping** — Any change to a public route, request field, response field, success status or error code is classified as a contract change and either stays backward-compatible or ships with a documented compatibility plan; an unclassified breaking change is a release blocker.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/**`, `src/contexts/**/contracts/dto/**` · Src: [6], [9], project: docs/api-contract.md
- **[API-VERSIONING-POSTURE-DOCUMENTED-CONTRACT] Versioning posture matches the documented contract** — The API versioning posture matches the documented compatibility contract and its recorded constraints.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/main.ts`, `src/infrastructure/api/server/**` · Src: [3], project: docs/api-contract.md
- **[API-PUBLISHED-PACKAGE-SEMVER-POLICY] The published package follows semver** — The published schema package follows the documented semantic-versioning policy for fixes, additive changes and breaking changes without per-change approval; its package version, entrypoint map and built entrypoints describe one public surface, and every declared consumer resolves a compatible published range.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/**`, `AGENTS.md` · Src: [9], project: docs/architecture.md §11, project: AGENTS.md
- **[API-PUBLISHED-EXPORTS-PURE-PUBLIC-SURFACE] Published exports expose only the pure public surface** — The published package exports only the documented pure symbols; DTO wrappers, controllers, modules, persistence schemas and repositories are never exported, and moving a shape between internal and published DTO layers keeps the exported symbol stable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/src/**`, `packages/schemas/package.json`, `packages/schemas/tsdown.config.ts` · Src: [9], project: docs/architecture.md §11
- **[API-DEPRECATION-PRECEDES-REMOVAL] Deprecation precedes removal** — Removing or renaming a public field or export requires a deprecation window or a major version; no field disappears silently from a DTO shape, an error code or the published package.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `packages/schemas/**`, `src/contexts/**/contracts/dto/**` · Src: [9], project: docs/architecture.md §11
- **[API-PUBLISHED-UNION-TYPES-RUNTIME-GUARDS] Published union types ship with runtime guards** — Every string-union type exported by the published schema package has a matching runtime type guard from the same entrypoint that accepts unknown input, returns a type predicate and matches exactly and case-sensitively, locked by automated tests.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `packages/schemas/src/**`, `src/contexts/**/domain/types/**`, `src/contexts/**/domain/rules/**`, `src/shared/domain/types/**`, `src/shared/domain/rules/**`, `src/shared/domain/value-objects/**` · Src: project: docs/architecture.md §11, project: AGENTS.md, project: docs/api-contract.md

## 7. Client tooling

- **[API-REQUEST-COLLECTION-FILES-NAMING-CONVENTION] Request collection files follow the documented naming convention** — Every request file follows the documented scope-verb-resource naming pattern and audience folder convention, and folder and environment files keep their documented names.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/bruno/Goat It/**` · Src: [8], project: docs/bruno.md, project: AGENTS.md
- **[API-COLLECTION-REQUESTS-ENVIRONMENT-SETTINGS] Collection requests resolve settings from the environment** — Every request resolves its base URL and credentials from environment variables with secret values marked secret and no hard-coded host or key; authenticated requests inherit authentication while public requests carry none, and example payloads mirror acceptance-test shapes.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/bruno/Goat It/**` · Src: [8], project: docs/bruno.md

## 8. Contract testing

- **[API-ERROR-PATHS-EXECUTABLE-CONTRACT-TESTS] Error paths are executable contract tests** — Acceptance scenarios assert each documented error envelope and status — including validation 400, authentication 401, not-found 404 and conflict 409 — for the endpoints that declare them, so the error table is tested rather than only described.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**` · Src: [2], [7], project: docs/api-contract.md
- **[API-DESCRIPTION-SMOKE-TESTED-DIFFED] The API description is smoke-tested and diffed** — The acceptance suite asserts that the documentation UI answers HTTP 200 and serves the generated API description, and a schema-diff or snapshot check detects an unintended contract change; a missing diff is a failure, not a pass.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `tests/acceptance/features/app/docs/**`, `scripts/**` · Src: [4], project: docs/api-contract.md
- **[API-DTO-SHAPE-SPECS-LOCK-CONTRACT] DTO shape specs lock the request/response contract** — DTO shape specs parse valid and invalid payloads for the top-level request and response shapes, assert that response shapes reject unknown keys and request shapes strip them, and cover nested shapes through their parents.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/application/dto/**`, `src/contexts/**/contracts/dto/**`, `src/shared/application/dto/**` · Src: [10], project: docs/architecture.md §7.1

## 9. Response shapes

- **[API-SUCCESS-PAYLOAD-CONTRACT-SERIALIZATION] Success payloads are serialized against their declared contract** — Success payloads are serialized against their declared response schema before leaving the process, so a handler return value that drifts from the contract fails response validation instead of silently leaking fields; the same declaration supplies the API description success response, and response object shapes carry the documented public-field metadata.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/**/application/dto/**`, `src/contexts/**/contracts/dto/**`, `src/shared/application/dto/**`, `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [10], [5], project: docs/architecture.md §7.1

## Sources

[1] NestJS — Controllers: https://docs.nestjs.com/controllers (fetched 2026-11-04)
[2] NestJS — Exception filters: https://docs.nestjs.com/exception-filters (fetched 2026-11-04)
[3] NestJS — Versioning: https://docs.nestjs.com/techniques/versioning (fetched 2026-11-04)
[4] NestJS — OpenAPI (Swagger) introduction: https://docs.nestjs.com/openapi/introduction (fetched 2026-11-04)
[5] nestjs-zod — README: https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04)
[6] OpenAPI Specification 3.1.0: https://spec.openapis.org/oas/v3.1.0.html (fetched 2026-11-04)
[7] RFC 9110 — HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110.html (fetched 2026-11-04)
[8] Bruno — Documentation: https://docs.usebruno.com/ (fetched 2026-11-04)
[9] Semantic Versioning 2.0.0: https://semver.org/ (fetched 2026-11-04)
[10] Zod — API reference: https://zod.dev/api (fetched 2026-11-04)
[11] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-11-04 (repo master)
[12] OWASP Error Handling Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html (fetched 2026-11-04)
[13] Performance budgets 101 (web.dev): https://web.dev/articles/performance-budgets-101 (fetched 2026-11-04)
[14] OpenAPI Specification: https://spec.openapis.org/oas/latest.html (fetched 2026-11-04)
