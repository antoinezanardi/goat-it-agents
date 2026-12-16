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
- [Sources](#sources)

## 1. Route design and inventory

- **[API-01] Route prefixes have one declaration and one audience namespace** — Route prefixes have a single declaration with no repeated literal, administrative resources stay under the documented admin namespace, and game resources stay outside it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/controllers/**`, `src/contexts/**/infrastructure/http/controllers/**` · Src: [1], project: docs/api-contract.md
- **[API-02] REST resource naming and method semantics** — Resource segments follow the documented plural kebab-case naming and never duplicate the HTTP method; the documented action and read subresources are the only exceptions, and method and status semantics follow the documented REST contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/shared/infrastructure/http/controllers/**` · Src: [1], [8], project: docs/api-contract.md
- **[API-03] Route inventory matches the documented contract exactly** — Every route compiled into the application appears exactly once in the documented route inventory with the same method, path, audience, authentication and success status, and every inventory entry resolves to a compiled route.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [1], project: docs/api-contract.md
- **[API-04] Path identifiers are validated before use** — Every resource identifier path parameter follows the documented naming and identifier-validation contract, rejecting a missing, non-string or malformed value with HTTP 400 before any use case executes.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/pipes/mongo/**`, `src/contexts/**/infrastructure/http/controllers/**` · Src: [1], [8], project: docs/api-contract.md
- **[API-05] Archive is an action subresource, not a hard delete** — Archiving is exposed as a POST action subresource that returns the archived resource with HTTP 200 for every archivable aggregate, and no hard-delete route exists.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/**/infrastructure/http/controllers/**` · Src: [1], [8], project: docs/api-contract.md

## 2. Request contracts

- **[API-06] Validation is wired end-to-end** — Every body and query binding is schema-validated at runtime before its handler executes, and no controller parses raw request data manually.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/contexts/**/infrastructure/http/dto/**`, `src/contexts/**/infrastructure/http/controllers/**` · Src: [2], [6], project: docs/api-contract.md
- **[API-07] Request shapes are permissive and strip unknown keys** — Every request shape strips unknown keys during validation, so unknown fields are never retained or persisted; no request shape forwards undeclared keys to later layers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/application/dto/**`, `src/shared/application/dto/**` · Src: [11], project: docs/api-contract.md, project: docs/architecture.md §7.1
- **[API-08] Limit semantics are shared and unambiguous** — The documented limit parameter is a coerced non-negative integer with its documented default, where zero means unlimited; the same key and semantics apply on every list endpoint, and no page or offset parameter exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/limit/**`, `src/contexts/**/application/dto/**` · Src: [11], project: docs/api-contract.md
- **[API-09] Sort contract is constrained per audience** — Only the documented sort-field and sort-direction parameters are accepted; sort direction allows only the documented directions, sort field is restricted to the documented per-audience allowlist, and each resource's default field and direction match the documented query contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/sort/**`, `src/contexts/**/application/dto/**`, `src/contexts/**/domain/constants/**` · Src: [11], project: docs/api-contract.md
- **[API-10] Question filter contract has explicit names and bounds** — The public question filter contract accepts only the documented filter names and enforces the documented bound and uniqueness rule for each, with any unbounded array recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question/application/dto/zod/validators/**` · Src: [11], project: docs/api-contract.md
- **[API-11] Random-search body is bounded** — The random-search body accepts only the documented filters, each with the documented bound and uniqueness rule; any unbounded array is recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/dto/find-random-questions-body/**`, `src/contexts/question/application/dto/zod/validators/**` · Src: [11], project: docs/api-contract.md
- **[API-12] Theme query contract stays narrower than the question contract** — The theme list accepts only the documented query keys, the admin variant adds only the documented administrative filters, and no question-only filter is accepted on a theme route.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/dto/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [11], project: docs/api-contract.md
- **[API-13] Localization input is validated on every route** — Localization input reads the first locale of Accept-Language, accepts only the documented locale set, falls back to the configured fallback locale when the header is absent or a wildcard, and returns HTTP 400 for an invalid locale before the handler runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**`, `src/shared/domain/value-objects/locale/**` · Src: [8], project: docs/api-contract.md

## 3. Response contracts

- **[API-14] Responses are strict, documented shapes** — Every response object DTO, including each list element, serializes only declared fields with the documented public-field metadata; no persistence document, framework type or internal mapping output is returned raw.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/**/application/dto/**`, `src/contexts/**/contracts/dto/**`, `src/shared/application/dto/**` · Src: [11], project: docs/architecture.md §7.1
- **[API-15] Public and admin response variants stay distinct** — Game and admin responses use distinct documented DTO shapes selected per audience: game responses expose resolved localized values only and admin responses expose the documented per-locale records and administrative fields, with neither exposing the other audience's fields.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/contracts/dto/**`, `src/contexts/**/application/mappers/**` · Src: [11], project: docs/api-contract.md
- **[API-16] Success status codes are explicit and correct** — Every route declares its success status explicitly according to the documented method semantics and success-status contract, never relying on a framework default, and no resource-returning route returns HTTP 204.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [6], [8], project: docs/api-contract.md
- **[API-17] Response serialization is enforced at runtime** — Success payloads are serialized against their declared response schema before leaving the process, so a handler return value that drifts from the contract fails response validation instead of silently leaking fields; the same declaration supplies the API description success response.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [6], project: docs/architecture.md §7.1
- **[API-18] List and single-resource envelopes stay unwrapped** — List endpoints return a bare JSON array and single-resource endpoints return a bare object, no ad-hoc wrapper object is introduced, and every resource-endpoint success response is JSON.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/shared/infrastructure/http/**` · Src: [8], project: docs/api-contract.md
- **[API-19] A list element has the single-resource shape** — For a given audience, the element type of a list response is exactly the single-resource response type — same fields, localization and nullability — so a client parses both with one contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [11], project: docs/api-contract.md
- **[API-20] CORS advertises only permitted headers and methods** — The CORS configuration allows only the documented browser-request headers, never the API-key credential header, and lists only implemented methods; browser API-key-authenticated calls remain unsupported by design and recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/cors/**`, `src/infrastructure/api/auth/constants/**` · Src: [8], project: docs/api-contract.md

## 4. Error contract

- **[API-21] Validation failures produce the fixed 400 envelope** — A validation failure returns HTTP 400 with the documented fixed validation error envelope, where each detail follows the documented validation-detail shape and no raw exception, stack or uncurated input dump is included.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/shared/application/dto/api-response-exception/**` · Src: [3], [6], project: docs/api-contract.md
- **[API-22] HTTP exceptions pass through unchanged** — Authentication, validation, localization and health HTTP exceptions keep their original status and body; the global error composition never wraps, relabels or downgrades a thrown HTTP exception.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/infrastructure/api/auth/**`, `src/shared/infrastructure/http/pipes/**` · Src: [3], project: docs/api-contract.md
- **[API-23] Domain errors map to the documented 4xx table** — Every mapped domain error appears in the documented mapping table with exactly one client-actionable status and the documented body shape; no mapped error is missing or mapped twice.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/contexts/**/domain/errors/**` · Src: [3], project: docs/api-contract.md, project: docs/architecture.md §7.4
- **[API-24] Error codes derive stably and uniquely from class names** — Every mapped domain error exposes a deterministic error code derived solely from its class name by stripping the error suffix and kebab-casing the remainder, never hand-written; each mapped class yields a unique code and the derivation is covered by tests.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/shared/infrastructure/http/errors/helpers/**` · Src: [3], project: docs/api-contract.md
- **[API-25] The generic 500 body is the stock error shape** — An unknown or unclassified error is logged and answered with the documented generic HTTP 500 body; no domain, persistence or driver message reaches the client, and the absence of an error code on 500 is a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**` · Src: [3], project: docs/api-contract.md
- **[API-26] Write/read-back errors stay intentionally unmapped** — Every write/read-back error class is absent from the error mapping table and its HTTP 500 outcome is locked by automated tests, matching the documented class list.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/question/domain/errors/**` · Src: [3], project: docs/architecture.md §7.4
- **[API-27] No internal detail leaks through an error response** — Error bodies never contain stack traces, database or persistence-layer error text, file paths, query fragments or raw infrastructure exception messages; only curated domain messages, HTTP labels, validation details and derived error codes are exposed.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/shared/infrastructure/http/errors/**` · Src: [3], project: docs/api-contract.md
- **[API-28] Error status and content type are internally consistent** — Every error response is application/json with a numeric status code equal to the HTTP status line; no route returns an error payload with HTTP 200 and no API error is rendered as HTML.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/infrastructure/api/server/**` · Src: [3], [8]

## 5. OpenAPI and Swagger

- **[API-29] The API documentation UI is served outside production** — Outside production, the generated API description is built and the API documentation UI answers HTTP 200 over real HTTP; production availability follows the documented exposure policy.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `tests/acceptance/features/app/docs/**` · Src: [5], project: docs/api-contract.md
- **[API-30] Every operation has a summary, a description and a tag** — Each route declares a non-empty summary, a non-empty description and at least one tag from the documented shared tag set; no route is left with framework-generated default metadata.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/server/swagger/constants/**` · Src: [5], project: docs/api-contract.md
- **[API-31] Success responses are generated from the runtime schemas** — Every route declares its success response from the same schema DTO wrapper used at runtime, so the generated API description schema and the runtime serializer cannot drift apart.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/app/controllers/**`, `src/infrastructure/api/health/controllers/**` · Src: [5], [6], project: docs/api-contract.md
- **[API-32] The API-key security scheme is declared** — The generated API description declares the API-key security scheme for the documented credential header, every authenticated operation references it, and public operations declare an empty security requirement.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**`, `src/infrastructure/api/auth/**` · Src: [5], [7], project: docs/api-contract.md
- **[API-33] Error responses are documented per operation** — Each operation documents its documented 4xx and 5xx error responses with the shared error envelope, including the health route's 503, so validation, authentication and domain error statuses are discoverable from the generated description.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/http/controllers/**`, `src/infrastructure/api/health/controllers/**`, `src/shared/application/dto/api-response-exception/**` · Src: [5], [7], project: docs/api-contract.md

## 6. Versioning and compatibility

- **[API-34] Contract changes are classified before shipping** — Any change to a public route, request field, response field, success status or error code is classified as a contract change and either stays backward-compatible or ships with a documented compatibility plan; an unclassified breaking change is a release blocker.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/**`, `src/contexts/**/contracts/dto/**` · Src: [7], [10], project: docs/api-contract.md
- **[API-35] The versioning posture is explicit** — The API exposes no global path prefix and no URI, header or media-type versioning, matching the documented compatibility posture and its recorded limitation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/main.ts`, `src/infrastructure/api/server/**` · Src: [4], project: docs/api-contract.md
- **[API-36] The published package follows semver** — The published schema package follows the documented semantic-versioning policy for fixes, additive changes and breaking changes without per-change approval; its package version, entrypoint map and built entrypoints describe one public surface, and every declared consumer resolves a compatible published range.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/**`, `AGENTS.md` · Src: [10], project: docs/architecture.md §11, project: AGENTS.md
- **[API-37] Published exports expose only the pure public surface** — The published package exports only the documented pure symbols; DTO wrappers, controllers, modules, persistence schemas and repositories are never exported, and moving a shape between internal and published DTO layers keeps the exported symbol stable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `packages/schemas/src/**`, `packages/schemas/package.json`, `packages/schemas/tsdown.config.ts` · Src: [10], project: docs/architecture.md §11
- **[API-38] Deprecation precedes removal** — Removing or renaming a public field or export requires a deprecation window or a major version; no field disappears silently from a DTO shape, an error code or the published package.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `packages/schemas/**`, `src/contexts/**/contracts/dto/**` · Src: [10], project: docs/architecture.md §11
- **[API-46] Published union types ship with runtime guards** — Every string-union type exported by the published schema package has a matching runtime type guard from the same entrypoint that accepts unknown input, returns a type predicate and matches exactly and case-sensitively, locked by automated tests.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `packages/schemas/src/**`, `src/contexts/**/domain/types/**`, `src/contexts/**/domain/rules/**`, `src/shared/domain/types/**`, `src/shared/domain/rules/**`, `src/shared/domain/value-objects/**` · Src: project: docs/architecture.md §11, project: AGENTS.md, project: docs/api-contract.md

## 7. Client tooling

- **[API-39] Request collection files follow the documented naming convention** — Every request file follows the documented scope-verb-resource naming pattern and audience folder convention, and folder and environment files keep their documented names.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/bruno/Goat It/**` · Src: [9], project: docs/bruno.md, project: AGENTS.md
- **[API-40] The request collection covers every documented route** — Every route in the documented route inventory has a corresponding collection request, no request targets a removed route, and any intentional gap is recorded in the collection documentation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/bruno/Goat It/**` · Src: [9], project: docs/bruno.md
- **[API-41] Collection requests resolve settings from the environment** — Every request resolves its base URL and credentials from environment variables with secret values marked secret and no hard-coded host or key; authenticated requests inherit authentication while public requests carry none, and example payloads mirror acceptance-test shapes.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `configs/bruno/Goat It/**` · Src: [9], project: docs/bruno.md

## 8. Contract testing

- **[API-42] Acceptance suites cover every route's happy path** — Every route in the documented inventory has at least one acceptance scenario that sends a real HTTP request and asserts the documented success status and response shape.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/**` · Src: [8], project: docs/api-contract.md
- **[API-43] Error paths are executable contract tests** — Acceptance scenarios assert each documented error envelope and status — including validation 400, authentication 401, not-found 404 and conflict 409 — for the endpoints that declare them, so the error table is tested rather than only described.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**` · Src: [3], [8], project: docs/api-contract.md
- **[API-44] The API description is smoke-tested and diffed** — The acceptance suite asserts that the documentation UI answers HTTP 200 and serves the generated API description, and a schema-diff or snapshot check detects an unintended contract change; a missing diff is a GAP, not a pass.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `tests/acceptance/features/app/docs/**`, `scripts/**` · Src: [5], project: docs/api-contract.md
- **[API-45] DTO shape specs lock the request/response contract** — DTO shape specs parse valid and invalid payloads for the top-level request and response shapes, assert that response shapes reject unknown keys and request shapes strip them, and cover nested shapes through their parents.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/application/dto/**`, `src/contexts/**/contracts/dto/**`, `src/shared/application/dto/**` · Src: [11], project: docs/architecture.md §7.1

## Sources

[1] NestJS — Controllers: https://docs.nestjs.com/controllers (fetched 2026-11-04)
[2] NestJS — Validation: https://docs.nestjs.com/techniques/validation (fetched 2026-11-04)
[3] NestJS — Exception filters: https://docs.nestjs.com/exception-filters (fetched 2026-11-04)
[4] NestJS — Versioning: https://docs.nestjs.com/techniques/versioning (fetched 2026-11-04)
[5] NestJS — OpenAPI (Swagger) introduction: https://docs.nestjs.com/openapi/introduction (fetched 2026-11-04)
[6] nestjs-zod — README: https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04)
[7] OpenAPI Specification 3.1.0: https://spec.openapis.org/oas/v3.1.0.html (fetched 2026-11-04)
[8] RFC 9110 — HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110.html (fetched 2026-11-04)
[9] Bruno — Documentation: https://docs.usebruno.com/ (fetched 2026-11-04)
[10] Semantic Versioning 2.0.0: https://semver.org/ (fetched 2026-11-04)
[11] Zod — API reference: https://zod.dev/api (fetched 2026-11-04)
