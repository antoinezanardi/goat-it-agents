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
- [7. Framework-version hygiene](#7-framework-version-hygiene)
- [8. Stack currency and deprecations](#8-stack-currency-and-deprecations)
- [Sources](#sources)

## 1. NestJS 12 correctness

- **[STACK-DI-METADATA-IMPORT-STYLE] DI metadata survives the import style** — Constructor-injected classes and DTOs used in decorated parameters are value imports, never type-only imports; only type-only symbols use type-only imports, and the documented type-import lint rule stays off so runtime parameter metadata works.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `oxlint.config.jsonc` · Src: [2], project: AGENTS.md, project: docs/architecture.md §9
- **[STACK-EXPLICIT-MODULE-DEPENDENCY-GRAPH] Modules declare the graph explicitly** — Every module declares its complete dependency graph explicitly; providers are exported only for cross-module injection, module classes are never injected as providers, and dynamic modules are configured once and re-exported rather than reconfigured per importer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/contexts/*/*.module.ts`, `src/infrastructure/**/*.module.ts` · Src: [1], project: docs/architecture.md §6.2
- **[STACK-LOGGER-MODULE-SINGLE-REGISTRATION] The logger module is registered exactly once** — The logging module is registered exactly once in the root module through its root configuration; no feature module imports the bare logging module, so request logging is not registered twice.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/**/*.module.ts` · Src: [20], project: docs/architecture.md §4.6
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
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/server/server.ts`, `package.json` · Src: [4], [10]
- **[STACK-HTTP-ADAPTER-SERVER-REPLY-CONTRACT] HTTP adapter server and reply contracts are respected** — Server startup, reply handling, socket and elapsed-time reads, route metadata access and custom logger injection use the installed HTTP adapter's current API contracts; deprecated or renamed forms are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/app/filters/global-exception/**` · Src: [10], [8]
- **[STACK-HTTP-ADAPTER-REPLY-HANDLING-CONTRACT] Reply handling follows the HTTP adapter contract** — Exception replies are sent through the HTTP adapter's reply API, branching to the raw response only for the non-adapter test host; no raw response write occurs without hijacking the adapter reply, and no return value follows a manual reply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**` · Src: [9], [10]

## 3. Mongoose 9 usage

- **[STACK-SINGLE-ROOT-ODM-CONNECTION] Exactly one root ODM connection is created asynchronously** — Exactly one asynchronous root ODM connection is configured from validated settings; no feature module or repository opens a second connection.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/database/**`, `src/app/app.module.ts`, `src/infrastructure/api/config/schemas/**` · Src: [5], [12], project: docs/architecture.md §4.6, project: docs/data-model.md
- **[STACK-FEATURE-SCHEMA-PERSISTENCE-MODULE-REGISTRATION] Feature schemas are registered only by persistence modules** — Feature schemas are registered only by their owning persistence module, under the compiled schema name, and the collection name comes from the published persistence contract rather than a module literal.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/persistence/*-persistence.module.ts`, `src/contexts/*/infrastructure/persistence/mongoose/schemas/**` · Src: [5], [12], project: docs/architecture.md §6.2
- **[STACK-ODM-REMOVED-DEPRECATED-OPTION-ABSENCE] No removed or deprecated ODM options or signatures** — The codebase uses none of the removed connection options, deprecated query options or removed update signatures of the installed ODM; any update pipeline opts into pipeline mode as required by the current major.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [11]
- **[STACK-CURRENT-ODM-TYPINGS] Current ODM typings are used** — Filters use the current ODM filter type rather than the renamed type, document identifiers are treated as strings rather than any, and create/insert calls accept partial document values without the removed generic parameter.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts` · Src: [11]

## 4. Zod 4 and nestjs-zod

- **[STACK-GLOBAL-VALIDATION-PIPE-SINGLE-REGISTRATION] The global validation pipe is registered once** — The validation pipe is registered globally in the root module and no controller re-declares it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/contexts/*/infrastructure/http/controllers/**` · Src: [6], [15]
- **[STACK-SCHEMA-VALIDATION-BRIDGE-SUPPORTED-APIS] The schema-validation bridge uses supported APIs** — DTOs are created with the supported schema-DTO factory, responses use the supported response decorators, the response serializer interceptor is registered so response parsing runs, and the OpenAPI document passes through the supported cleanup helper; deprecated guard, validation and OpenAPI-adapter APIs are absent.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.dto.ts`, `src/**/*.controller.ts`, `src/infrastructure/api/server/swagger/**` · Src: [15]
- **[STACK-STRICT-RESPONSE-PERMISSIVE-REQUEST-CONTRACT] Strict responses and permissive requests are deliberate** — Response shapes use strict objects and request shapes use non-strict objects; public fields carry descriptions and examples, and shared validators and nested shapes are reused rather than redefined.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/application/dto/**`, `src/contexts/*/contracts/dto/**`, `src/shared/application/dto/**` · Src: [13], project: docs/architecture.md §7.1
- **[STACK-VALIDATION-SCHEMA-RUNTIME-INTERPRETATION] Validation schemas are interpreted, not compiled at runtime** — No production code compiles a validation schema at runtime; the published schema package remains free of application-only compilation optimization.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `packages/schemas/src/**` · Src: [14], project: docs/architecture.md §11

## 5. Build and module system

- **[STACK-COMPILER-DECORATOR-METADATA-COMPATIBILITY] The compiler emits framework-compatible decorator metadata** — The compiler parses decorators with decorator metadata and legacy decorators enabled, retains class names, maps path aliases and emits ES modules.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/swc/swc.config.json` · Src: [16], project: AGENTS.md
- **[STACK-FRAMEWORK-CLI-COMPILER-BUILDER-DEV-LOADER] The framework CLI drives the compiler builder and dev loader** — The framework CLI config selects the compiler builder with the documented compiler config, enables type checking, cleans the output directory on build, and starts the compiled output through the documented ESM loader for watch mode.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/nest/nest-cli.config.json` · Src: [16], project: AGENTS.md
- **[STACK-BUILT-ESM-IMPORT-EXTENSION-REWRITE] Built ESM imports receive extensions after compilation** — The build runs the framework compiler and then the documented alias rewriter in full-path mode, which rewrites alias specifiers and appends the module extension so emitted imports resolve under the runtime without a loader.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `configs/typescript/tsconfig.app.json` · Src: [17], [21], project: AGENTS.md
- **[STACK-COMPILER-CONFIG-BUILD-PIPELINE-ALIGNMENT] Compiler configuration matches the build pipeline** — Project compiler configurations use the documented module mode, resolution and target.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/typescript/tsconfig.app.json`, `configs/typescript/tsconfig.spec.json`, `tsconfig.json` · Src: [18], [19], project: docs/architecture.md
- **[STACK-BUILT-OUTPUT-RUNTIME-ALIAS-RESOLUTION] The built output resolves every alias at runtime** — A production build leaves no registered path alias specifier in the output directory, and every relative import in emitted files ends with the module extension so the production start command resolves without module-not-found errors.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [17], [21], project: AGENTS.md
- **[STACK-ES-MODULE-PACKAGE-WIDE] The package uses ES modules end to end** — The package declares module type and entry point, production source contains no CommonJS require or export syntax, relative specifiers in emitted code carry the extension the runtime requires, and the production start command runs the built entry under the declared runtime.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `src/**/*.ts` · Src: [21], project: AGENTS.md
- **[STACK-NATIVE-TYPECHECK-CLEAN-NOEMIT] The native type checker runs clean-build then no-emit** — The typecheck command runs the documented native compiler build in clean-build then no-emit mode and checks the compiler output contract without emitting.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `configs/typescript/tsconfig.app.json` · Src: [25], project: AGENTS.md

## 6. Observability stack

- **[STACK-APPLICATION-LOGGING-BUFFERED-BOOTSTRAP] Application logging bootstraps through buffered logs** — The app is created with log buffering enabled, the logging module is registered once with its root configuration, and the structured logger is installed as the framework logger before the server listens, so no startup log line is lost and boot and request logs share one pipeline.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/app/helpers/logger.helpers.ts`, `src/infrastructure/api/server/server.ts`, `src/app/helpers/**`, `src/infrastructure/api/server/**`, `src/app/**` · Src: [20], [24], [3], project: docs/security.md
- **[STACK-OPENAPI-DOCUMENT-DTO-SHAPE-GENERATION] OpenAPI documentation is generated from the same DTO shapes** — The OpenAPI document is built through the documented document builder, serializer and cleanup helpers, the documentation path and title come from constants, and documented response types are the validation-bridge wrappers rather than hand-maintained schemas.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/swagger/**` · Src: [7], [15], project: docs/architecture.md
- **[STACK-SHUTDOWN-SERVER-CLOSE-LOG-FLUSH] Shutdown closes the server and flushes logs** — When an asynchronous log destination or transport is configured, shutdown exits through the documented process-exit hook so buffered logs are not lost on termination.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/server.ts`, `src/app/helpers/logger.helpers.ts` · Src: [3], [20], project: docs/architecture.md

## 7. Framework-version hygiene

- **[STACK-FRAMEWORK-PACKAGE-SINGLE-MAJOR] Framework packages share one major** — All framework packages, including the HTTP adapter and ODM integration, resolve to the same framework major, and the HTTP adapter version matches the framework core rather than a stale peer.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json` · Src: [1], [4]

## 8. Stack currency and deprecations

- **[STACK-CLEAN-BUILD-DIAGNOSTICS] Build, boot and test runs print no deprecation diagnostics** — A build, development boot and acceptance run print no deprecation warning or diagnostic from the framework, HTTP adapter, ODM, schema library, validation bridge, logging integration or compiler; every warning is fixed or recorded as a decision.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [3], [10], [11], [15], [16], [23], [22]

## Sources

[1] NestJS — Modules: https://docs.nestjs.com/modules (fetched 2026-11-04)
[2] NestJS — Custom providers: https://docs.nestjs.com/fundamentals/custom-providers (fetched 2026-11-04)
[3] NestJS — Lifecycle events: https://docs.nestjs.com/fundamentals/lifecycle-events (fetched 2026-11-04)
[4] NestJS — Fastify adapter (performance): https://docs.nestjs.com/techniques/performance (fetched 2026-11-04)
[5] NestJS — MongoDB: https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04)
[6] NestJS — Validation: https://docs.nestjs.com/techniques/validation (fetched 2026-11-04)
[7] NestJS — OpenAPI: https://docs.nestjs.com/openapi/introduction (fetched 2026-11-04)
[8] Fastify — Server reference (`bodyLimit`, `requestTimeout`): https://fastify.dev/docs/latest/Reference/Server/ (fetched 2026-11-04)
[9] Fastify — Reply reference: https://fastify.dev/docs/latest/Reference/Reply/ (fetched 2026-11-04)
[10] Fastify — V5 migration guide: https://fastify.dev/docs/latest/Guides/Migration-Guide-V5/ (fetched 2026-11-04)
[11] Mongoose — Migrating from 8.x to 9.x: https://mongoosejs.com/docs/migrating_to_9.html (fetched 2026-11-04)
[12] Mongoose — Schemas guide: https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[13] Zod — Defining schemas: https://zod.dev/api (fetched 2026-11-04)
[14] Zod — AOT compilation (`z.compile`): https://zod.dev/compile (fetched 2026-11-04)
[15] nestjs-zod — README: https://github.com/BenLorantfy/nestjs-zod (fetched 2026-11-04)
[16] SWC — Compilation configuration: https://swc.rs/docs/configuration/compilation (fetched 2026-11-04)
[17] tsc-alias — README: https://github.com/justkey007/tsc-alias (fetched 2026-11-04)
[18] TypeScript blog — Announcing TypeScript 6.0: https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ (fetched 2026-11-04)
[19] TypeScript — TSConfig reference: https://www.typescriptlang.org/tsconfig/ (fetched 2026-11-04)
[20] nestjs-pino — README: https://github.com/iamolegga/nestjs-pino (fetched 2026-11-04)
[21] Node.js — Packages (`type`, `exports`, ESM): https://nodejs.org/api/packages.html (fetched 2026-11-04)
[22] Pinia — CHANGELOG (4.0.0 breaking changes, 4.1.0) — https://github.com/vuejs/pinia/blob/v4/packages/pinia/CHANGELOG.md — fetched 2026-10-31 (pinia 4.1)
[23] Nuxt — B5001 (missing compatibilityDate) — https://nuxt.com/docs/4.x/errors/b5001 — fetched 2026-10-31 (nuxt 4.6, docs 4.x)
[24] pino Redaction — https://github.com/pinojs/pino/blob/main/docs/redaction.md (fetched 2026-11-04; pino 10.3.1)
[25] TypeScript native preview (`typescript-go`, `tsgo`): https://github.com/microsoft/typescript-go (fetched 2026-11-04)
