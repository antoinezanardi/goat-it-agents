# STACK — Framework & stack correctness

Correct use of the framework and library APIs this API is built on: dependency injection and module metadata, lifecycle hooks and guards, the HTTP adapter, CORS, reply and request-limit semantics, ODM connection and schema registration, schema validation and serialization, the build and typecheck pipeline, structured logging, health checks, OpenAPI generation, runtime version alignment and framework-version hygiene. The bar is the installed major's documented API contract: deprecated, removed or version-specific behavior is a finding, while the documented architecture guide's recorded decisions remain binding.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** layering, file placement, module ownership and the published surface → ARCH · TypeScript strictness, naming, lint health, magic values and error-handling style → CODE · container, environment variables and runtime platform → PLAT · secrets, authentication and input-hardening consequences → SEC · timeout, retry and failure-mode behaviour → REL · log content and PII → PRIV/OPS · test strategy and coverage → TEST · actual MongoDB indexes and query plans → DATA · dependency advisories and upgrade bots → SUP

## Contents

- [1. NestJS 12 correctness](#1-nestjs-12-correctness)
- [2. Fastify 5 usage](#2-fastify-5-usage)
- [3. Mongoose 9 usage](#3-mongoose-9-usage)
- [4. Zod 4 and nestjs-zod](#4-zod-4-and-nestjs-zod)
- [5. Build and module system](#5-build-and-module-system)
- [6. Observability stack](#6-observability-stack)
- [7. Node and pnpm runtime alignment](#7-node-and-pnpm-runtime-alignment)
- [8. Framework-version hygiene](#8-framework-version-hygiene)
- [Sources](#sources)

## 1. NestJS 12 correctness

- **[STACK-DI-METADATA-IMPORT-STYLE] DI metadata survives the import style** — Constructor-injected classes and DTOs used in decorated parameters are value imports, never type-only imports; only type-only symbols use type-only imports, and the documented type-import lint rule stays off so runtime parameter metadata works.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `oxlint.config.jsonc` · Src: [2], project: AGENTS.md, project: docs/architecture.md §9
- **[STACK-EXPLICIT-MODULE-DEPENDENCY-GRAPH] Modules declare the graph explicitly** — Every module declares its complete dependency graph explicitly; providers are exported only for cross-module injection, module classes are never injected as providers, and dynamic modules are configured once and re-exported rather than reconfigured per importer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/contexts/*/*.module.ts`, `src/infrastructure/**/*.module.ts` · Src: [1], project: docs/architecture.md §6.2
- **[STACK-LOGGER-MODULE-SINGLE-REGISTRATION] The logger module is registered exactly once** — The logging module is registered exactly once in the root module through its root configuration; no feature module imports the bare logging module, so request logging is not registered twice.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/**/*.module.ts` · Src: [23], project: docs/architecture.md §4.6
- **[STACK-LIFECYCLE-HOOK-INTERFACE-AWAIT] Lifecycle hooks implement their interfaces and are awaited** — A class using a lifecycle hook implements the matching framework interface, returns a promise for async work so startup and shutdown wait for it, and shutdown hooks are enabled before listening.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], project: docs/architecture.md §6.1
- **[STACK-THIN-CONTROLLER-USE-CASE-DELEGATION] Controllers stay thin and delegate to use cases** — A controller only adapts the HTTP boundary: it binds validated DTO wrappers, reads the localized request context, delegates to one use case and maps the response shape; it performs no repository or ODM access, business rule or HTTP status mapping owned by centralized exception handling.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/http/controllers/**` · Src: [1], project: docs/architecture.md §4.3
- **[STACK-GUARD-DECORATOR-FRAMEWORK-METADATA] Authorization guards and decorators use framework metadata** — Authentication is applied through framework guard and auth decorators, never manual header parsing in controllers; a guard implements the framework guard contract and returns a boolean or throws a framework HTTP exception.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/auth/**`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [1], project: docs/architecture.md §4.6
- **[STACK-INJECTION-TOKEN-OWNER-EXPORT] Injection tokens are exported by their owner** — Every symbol token is declared with its owner, provided by the owning persistence module and exported before any consumer module injects it; every class token injected across a module boundary appears in the owning module's exports.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/domain/repositories/*.constants.ts`, `src/contexts/*/infrastructure/persistence/*-persistence.module.ts` · Src: [2], project: docs/architecture.md §6.3
- **[STACK-STATELESS-PROVIDER-SINGLETON-SCOPE] Stateless providers keep the default singleton scope** — Controllers, use cases, repositories, guards and mappers stay in the default singleton scope; request-scoped providers exist only for per-request state and carry a documented reason.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts` · Src: [2], project: docs/architecture.md §6.3

## 2. Fastify 5 usage

- **[STACK-SINGLE-HTTP-ADAPTER] One HTTP adapter is used** — The application is created with the application's own HTTP adapter; no alternative adapter package or middleware is present, and adapter-specific reply types are used only at the HTTP boundary.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/server/server.ts`, `package.json` · Src: [4], [11]
- **[STACK-HTTP-ADAPTER-SERVER-REPLY-CONTRACT] HTTP adapter server and reply contracts are respected** — Server startup, reply handling, socket and elapsed-time reads, route metadata access and custom logger injection use the installed HTTP adapter's current API contracts; deprecated or renamed forms are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/app/filters/global-exception/**` · Src: [11], [9]
- **[STACK-EXPLICIT-CORS-WILDCARD-CREDENTIAL-EXCLUSION] CORS is configured explicitly without wildcard credentials** — CORS is configured through the documented explicit origin, methods, allowed-headers and credentials settings; credentials stay disabled while the origin is a wildcard, and enabling credentials requires an explicit origin list.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/server/cors/**`, `src/infrastructure/api/config/**` · Src: [25], [4], project: docs/architecture.md
- **[STACK-PAYLOAD-REQUEST-LIMITS-EXPLICIT-DOCUMENTED] Payload and request limits are explicit or documented** — Request body limit and request or connection timeouts are either configured explicitly for an internet-facing API or recorded as deliberate reliance on the adapter defaults in the operations guide; the documented default sizes are the reference.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/server.ts`, `docs/operations.md` · Src: [9], project: docs/operations.md
- **[STACK-HTTP-ADAPTER-REPLY-HANDLING-CONTRACT] Reply handling follows the HTTP adapter contract** — Exception replies are sent through the HTTP adapter's reply API, branching to the raw response only for the non-adapter test host; no raw response write occurs without hijacking the adapter reply, and no return value follows a manual reply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**` · Src: [10], [11]

## 3. Mongoose 9 usage

- **[STACK-SINGLE-ROOT-ODM-CONNECTION] Exactly one root ODM connection is created asynchronously** — Exactly one root ODM connection is configured from validated settings; no feature module creates a second root connection.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/database/**`, `src/app/app.module.ts` · Src: [5], project: docs/architecture.md §4.6
- **[STACK-FEATURE-SCHEMA-PERSISTENCE-MODULE-REGISTRATION] Feature schemas are registered only by persistence modules** — Feature schemas are registered only by their owning persistence module, under the compiled schema name, and the collection name comes from the published persistence contract rather than a module literal.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/persistence/*-persistence.module.ts`, `src/contexts/*/infrastructure/persistence/mongoose/schemas/**` · Src: [5], [13], project: docs/architecture.md §6.2
- **[STACK-BOUNDED-OBSERVABLE-CONNECTION-LIFECYCLE] The connection lifecycle is bounded and observable** — Connection attempts set both the documented server-selection and connection timeouts, retries are bounded by the documented attempt and delay settings, and connected and disconnected events are logged through the framework logger.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/**` · Src: [5], [12], project: docs/architecture.md
- **[STACK-ODM-REMOVED-DEPRECATED-OPTION-ABSENCE] No removed or deprecated ODM options or signatures** — The codebase uses none of the removed connection options, deprecated query options or removed update signatures of the installed ODM; any update pipeline opts into pipeline mode as required by the current major.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [12]
- **[STACK-CURRENT-ODM-TYPINGS] Current ODM typings are used** — Filters use the current ODM filter type rather than the renamed type, document identifiers are treated as strings rather than any, and create/insert calls accept partial document values without the removed generic parameter.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts` · Src: [12]

## 4. Zod 4 and nestjs-zod

- **[STACK-GLOBAL-VALIDATION-PIPE-SINGLE-REGISTRATION] The global validation pipe is registered once** — The validation pipe is registered globally in the root module, so every body, query and parameter DTO wrapper is parsed before the handler runs; no controller re-declares the pipe and no raw object reaches a use case unvalidated.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [6], [17]
- **[STACK-SCHEMA-VALIDATION-BRIDGE-SUPPORTED-APIS] The schema-validation bridge uses supported APIs** — DTOs are created with the supported schema-DTO factory, responses use the supported response decorators, the response serializer interceptor is registered so response parsing runs, and the OpenAPI document passes through the supported cleanup helper; deprecated guard, validation and OpenAPI-adapter APIs are absent.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.dto.ts`, `src/**/*.controller.ts`, `src/infrastructure/api/server/swagger/**` · Src: [17]
- **[STACK-STRICT-RESPONSE-PERMISSIVE-REQUEST-CONTRACT] Strict responses and permissive requests are deliberate** — Response shapes use strict objects and request shapes use non-strict objects; public fields carry descriptions and examples, and shared validators and nested shapes are reused rather than redefined.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/application/dto/**`, `src/contexts/*/contracts/dto/**`, `src/shared/application/dto/**` · Src: [14], project: docs/architecture.md §7.1
- **[STACK-VALIDATION-SCHEMA-RUNTIME-INTERPRETATION] Validation schemas are interpreted, not compiled at runtime** — No production code compiles a validation schema at runtime; the published schema package remains free of application-only compilation optimization.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `packages/schemas/src/**` · Src: [16], project: docs/architecture.md §11
- **[STACK-VALIDATION-SCHEMA-DEPRECATION-AVOIDANCE] Validation-schema deprecations are avoided** — String formats, enums, object strictness, composition, error messaging and error formatting use the installed major's current schema API; deprecated format helpers, object modes, composition methods, error formatting calls and promise schemas are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `packages/schemas/src/**` · Src: [15], [14]
- **[STACK-BOOLEAN-NUMERIC-STRING-COERCION-AVOIDANCE] Implicit coercion of booleans and numeric strings is avoided** — Boolean inputs carried as strings use the documented string-to-boolean schema or explicit enum rather than boolean coercion; numeric coercion is never applied to a value that may be an empty string without a guard.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/config/schemas/env.schema.ts`, `src/contexts/*/application/dto/**` · Src: [14], [15], project: docs/architecture.md

## 5. Build and module system

- **[STACK-ES-MODULE-PACKAGE-WIDE] The package uses ES modules end to end** — The package declares module type and main entry, production source contains no CommonJS require or module export syntax, relative imports in emitted code end in the documented extension, and the production start command runs the built entry under the declared runtime.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `src/**/*.ts` · Src: [24], project: AGENTS.md
- **[STACK-COMPILER-DECORATOR-METADATA-COMPATIBILITY] The compiler emits framework-compatible decorator metadata** — The compiler parses decorators with decorator metadata and legacy decorators enabled, retains class names, maps path aliases and emits ES modules.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/swc/swc.config.json` · Src: [18], project: AGENTS.md
- **[STACK-FRAMEWORK-CLI-COMPILER-BUILDER-DEV-LOADER] The framework CLI drives the compiler builder and dev loader** — The framework CLI config selects the compiler builder with the documented compiler config, enables type checking, cleans the output directory on build, and starts the compiled output through the documented ESM loader for watch mode.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/nest/nest-cli.config.json` · Src: [18], project: AGENTS.md
- **[STACK-BUILT-ESM-IMPORT-EXTENSION-REWRITE] Built ESM imports receive extensions after compilation** — The build runs the framework compiler and then the documented alias rewriter in full-path mode, which rewrites alias specifiers and appends the module extension so emitted imports resolve under the runtime without a loader.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `configs/typescript/tsconfig.app.json` · Src: [19], [24], project: AGENTS.md
- **[STACK-COMPILER-CONFIG-BUILD-PIPELINE-ALIGNMENT] Compiler configuration matches the build pipeline** — Project compiler configurations keep the documented strict flags enabled, use the documented module mode, resolution and target, and use no compiler option deprecated by the installed compiler major.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/typescript/tsconfig.app.json`, `configs/typescript/tsconfig.spec.json`, `tsconfig.json` · Src: [20], [22], project: docs/architecture.md
- **[STACK-DOCUMENTED-NATIVE-TYPECHECKER-GATE] The documented native typechecker is the typecheck gate** — The typecheck command runs the documented native compiler build in clean-build then no-emit mode; it checks the compiler output contract without emitting, stays separate from the build command, and is a documented quality gate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `configs/typescript/tsconfig.app.json` · Src: [21], project: AGENTS.md
- **[STACK-BUILT-OUTPUT-RUNTIME-ALIAS-RESOLUTION] The built output resolves every alias at runtime** — A production build leaves no registered path alias specifier in the output directory, and every relative import in emitted files ends with the module extension so the production start command resolves without module-not-found errors.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [19], [24], project: AGENTS.md

## 6. Observability stack

- **[STACK-APPLICATION-LOGGING-BUFFERED-BOOTSTRAP] Application logging bootstraps through buffered logs** — The app is created with buffered logs enabled, the logging module is registered once with its root configuration, and the application logger is installed as the framework logger after container creation.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/app/helpers/logger.helpers.ts`, `src/infrastructure/api/server/server.ts` · Src: [23]
- **[STACK-PRODUCTION-STRUCTURED-TRANSPORT-FREE-LOGGING] Production logging is structured and transport-free** — Pretty development logging is configured only outside production; production writes JSON to stdout without a worker-thread transport, and request/response logs come from the HTTP logger middleware rather than hand-written console calls.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/helpers/logger.helpers.ts` · Src: [23]
- **[STACK-HEALTH-CHECK-DATABASE-DOCS-ENDPOINT] Health checks cover the database and the documentation endpoint** — Health checks include the ODM database ping and the documentation endpoint ping; an unavailable dependency surfaces as 503 Service Unavailable through the health controller.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/health/**` · Src: [8]
- **[STACK-OPENAPI-DOCUMENT-DTO-SHAPE-GENERATION] OpenAPI documentation is generated from the same DTO shapes** — The OpenAPI document is built through the documented document builder, serializer and cleanup helpers, the documentation path and title come from constants, and documented response types are the validation-bridge wrappers rather than hand-maintained schemas.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**` · Src: [7], [17], project: docs/architecture.md
- **[STACK-SHUTDOWN-SERVER-CLOSE-LOG-FLUSH] Shutdown closes the server and flushes logs** — Shutdown hooks are enabled at bootstrap; when an asynchronous log destination or transport is configured, shutdown exits through the documented process-exit hook so buffered logs are not lost on termination.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/server.ts`, `src/app/helpers/logger.helpers.ts` · Src: [3], [23], project: docs/architecture.md

## 7. Node and pnpm runtime alignment

- **[STACK-RUNTIME-PACKAGE-MANAGER-VERSION-ALIGNMENT] Runtime and package-manager versions agree everywhere** — The declared runtime and package-manager version pair is consistent across the package manifest engine declaration, version file, container base image, package-manager pin and CI installation sources (verified: node 26.14.0; pnpm 12.25.1).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `package.json`, `configs/node/.node-version`, `Dockerfile` · Src: project: AGENTS.md, project: package.json
- **[STACK-RUNTIME-MAJOR-DEPENDENCY-ENGINE-MINIMUM] The declared runtime major satisfies every dependency minimum** — The declared runtime engine major is at least every production dependency's engine minimum, and no runtime API used by the application is newer than the declared engine (verified: node 26; nestjs 12; fastify 5; mongoose 9; nestjs-pino 5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `configs/node/.node-version` · Src: [11], [12], [23], project: package.json

## 8. Framework-version hygiene

- **[STACK-FRAMEWORK-PACKAGE-SINGLE-MAJOR] Framework packages share one major** — All framework packages, including the HTTP adapter and ODM integration, resolve to the same framework major, and the HTTP adapter version matches the framework core rather than a stale peer.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json` · Src: [1], [4]
- **[STACK-FRAMEWORK-DEPRECATION-WARNING-ABSENCE] No deprecated framework API or startup warning remains** — A build, development boot and acceptance run print no deprecation warning or diagnostic from the framework, HTTP adapter, ODM, schema library, validation bridge, logging integration or compiler; every warning is fixed or recorded as a decision.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [3], [11], [12], [17], [18]

## Sources

[1] NestJS — Modules: https://docs.nestjs.com/modules (fetched 2026-11-04)
[2] NestJS — Custom providers: https://docs.nestjs.com/fundamentals/custom-providers (fetched 2026-11-04)
[3] NestJS — Lifecycle events: https://docs.nestjs.com/fundamentals/lifecycle-events (fetched 2026-11-04)
[4] NestJS — Fastify adapter (performance): https://docs.nestjs.com/techniques/performance (fetched 2026-11-04)
[5] NestJS — MongoDB: https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04)
[6] NestJS — Validation: https://docs.nestjs.com/techniques/validation (fetched 2026-11-04)
[7] NestJS — OpenAPI: https://docs.nestjs.com/openapi/introduction (fetched 2026-11-04)
[8] NestJS — Terminus health checks: https://docs.nestjs.com/recipes/terminus (fetched 2026-11-04)
[9] Fastify — Server reference (`bodyLimit`, `requestTimeout`): https://fastify.dev/docs/latest/Reference/Server/ (fetched 2026-11-04)
[10] Fastify — Reply reference: https://fastify.dev/docs/latest/Reference/Reply/ (fetched 2026-11-04)
[11] Fastify — V5 migration guide: https://fastify.dev/docs/latest/Guides/Migration-Guide-V5/ (fetched 2026-11-04)
[12] Mongoose — Migrating from 8.x to 9.x: https://mongoosejs.com/docs/migrating_to_9.html (fetched 2026-11-04)
[13] Mongoose — Schemas guide: https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[14] Zod — Defining schemas: https://zod.dev/api (fetched 2026-11-04)
[15] Zod — v4 migration guide: https://zod.dev/v4/changelog (fetched 2026-11-04)
[16] Zod — AOT compilation (`z.compile`): https://zod.dev/compile (fetched 2026-11-04)
[17] nestjs-zod — README: https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04)
[18] SWC — Compilation configuration: https://swc.rs/docs/configuration/compilation (fetched 2026-11-04)
[19] tsc-alias — README: https://github.com/justkey007/tsc-alias (fetched 2026-11-04)
[20] TypeScript blog — Announcing TypeScript 6.0: https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ (fetched 2026-11-04)
[21] TypeScript native preview (`typescript-go`, `tsgo`): https://github.com/microsoft/typescript-go (fetched 2026-11-04)
[22] TypeScript — TSConfig reference: https://www.typescriptlang.org/tsconfig/ (fetched 2026-11-04)
[23] nestjs-pino — README: https://github.com/iamolegga/nestjs-pino (fetched 2026-11-04)
[24] Node.js — Packages (`type`, `exports`, ESM): https://nodejs.org/api/packages.html (fetched 2026-11-04)
[25] NestJS — CORS: https://docs.nestjs.com/security/cors (fetched 2026-11-04)
