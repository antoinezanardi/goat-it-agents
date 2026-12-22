# ARCH — Architecture & design

Conformance of the repository to its documented architecture guide: layering and dependency direction, module wiring, the cross-context published surface, path aliases and import conventions, error classification and placement, test placement, and repository tooling layout. The bar is the documented architecture: a file in the wrong area, an outward dependency, a missing companion or an undocumented exception is a finding, while any deliberate deviation lives in the architecture guide's recorded decisions.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** framework API correctness (NestJS DI runtime, Fastify adapter behaviour, Mongoose options, Zod/nestjs-zod usage, SWC/ESM build mechanics) → STACK · TypeScript strictness, naming, exports, magic values, lint health and error-handling style → CODE · test strategy, coverage, mutation and acceptance execution → TEST · actual MongoDB schemas, indexes and query shapes → DATA · container, environment and runtime platform → PLAT · secrets, authentication and input-hardening consequences → SEC · timeout, retry and failure-mode behaviour → REL

## Contents

- [1. Layering and dependency direction](#1-layering-and-dependency-direction)
- [2. File placement and naming](#2-file-placement-and-naming)
- [3. Module wiring](#3-module-wiring)
- [4. Cross-context published surface](#4-cross-context-published-surface)
- [5. Error placement and classification](#5-error-placement-and-classification)
- [6. Test placement](#6-test-placement)
- [Sources](#sources)

## 1. Layering and dependency direction

- **[ARCH-DOMAIN-PURE-DETERMINISTIC-FRAMEWORK-FREE] Domain stays pure, deterministic and framework-free** — Domain modules satisfy the documented domain purity policy: they import only permitted domain-layer dependencies and perform no framework, I/O, clock, network or environment access.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/*/domain/**`, `src/shared/domain/**` · Src: [5], project: docs/architecture.md §3.3, project: docs/architecture.md §3.4, project: docs/architecture.md §4.1, project: docs/architecture.md §12.2
- **[ARCH-APPLICATION-INWARD-FRAMEWORK-FREE] Application depends inward and imports no framework** — Application-layer modules import only the documented application-layer dependencies and no framework, persistence or infrastructure package.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/*/application/**`, `src/shared/application/**` · Src: project: docs/architecture.md §3.3, project: docs/architecture.md §4.2, project: docs/architecture.md §12.2
- **[ARCH-INFRASTRUCTURE-INWARD-CONTEXT-ISOLATION] Infrastructure depends inward and never sideways across contexts** — Infrastructure modules import only their own context's layers, the shared kernel, framework packages and documented cross-cutting infrastructure, and no other context's non-published internals or the application shell.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/**` · Src: project: docs/architecture.md §3.2, project: docs/architecture.md §4.3
- **[ARCH-CONTRACTS-PURE-FACADE] Contracts remain a pure facade** — Contract modules import only the documented pure dependencies and no application, infrastructure, ODM, HTTP framework or validation-bridge package.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/contracts/**` · Src: project: docs/architecture.md §3.2, project: docs/architecture.md §4.4, project: docs/architecture.md §12.1
- **[ARCH-SHARED-KERNEL-CONTEXT-FREE-DIRECTIONAL] Shared kernel stays context-free and one-way** — Shared modules import no bounded context and no application shell, and shared layers respect the documented one-way direction with only the recorded exception.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/shared/**` · Src: [5], project: docs/architecture.md §3.3, project: docs/architecture.md §4.5, project: docs/architecture.md §13
- **[ARCH-CROSS-CUTTING-INFRASTRUCTURE-CONTEXT-FREE] Cross-cutting infrastructure stays context-free** — Cross-cutting infrastructure imports only shared layers, framework packages and its own subtree; no bounded context or application shell is imported, and the server boundary receives the application module as a parameter and never imports it.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/**`, `src/infrastructure/api/server/server.ts` · Src: project: docs/architecture.md §3.1, project: docs/architecture.md §4.6, project: docs/architecture.md §6.1
- **[ARCH-APPLICATION-SHELL-PURE-COMPOSITION] Application shell composes but owns no business logic** — Application shell files contain only the documented composition and boundary responsibilities, own no business rule, repository access or domain decision, and are imported by no bounded context.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/**` · Src: project: docs/architecture.md §2.1, project: docs/architecture.md §4.6

## 2. File placement and naming

- **[ARCH-DOMAIN-ERROR-SINGLE-CLASS-SUBDIRECTORY] Domain errors keep one class per subdirectory** — Each domain error follows the documented one-error-per-directory layout with a colocated spec; only the documented grouped infrastructure error files share a file.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/errors/**`, `src/**/*.errors.ts`, `src/contexts/question/domain/errors/**`, `src/contexts/question-theme/domain/errors/**` · Src: project: docs/architecture.md §7.4, project: docs/architecture.md §8.1, project: docs/architecture.md §8.3, project: docs/domain-logic.md
- **[ARCH-USE-CASE-FOLDER-ROOT-LAYOUT] Use-case folders keep only the use case at their root** — Use-case folders follow the documented layout for use cases, specs and supporting artifacts.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**` · Src: project: docs/architecture.md §4.2, project: docs/architecture.md §8.1
- **[ARCH-DTO-SHAPES-WRAPPERS-SEPARATE-DIRECTIONAL] DTO shapes and wrappers are separate, one-way files** — DTO shapes and wrappers are separate files with a one-way dependency from wrapper to shape only; shapes import no wrapper, mappers and use cases import no wrapper, and controllers bind wrappers as value imports.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/*/application/dto/**`, `src/contexts/*/contracts/dto/**`, `src/contexts/*/infrastructure/http/dto/**` · Src: [1], project: docs/architecture.md §7.1, project: docs/architecture.md §8.1
- **[ARCH-PERSISTENCE-SCHEMAS-REPOSITORIES-PIPELINES-LAYOUT] Persistence follows the documented schemas-repositories-pipelines layout** — Persistence artifacts follow the documented schema, repository, pipeline, mapper and helper layout, with only the documented compiled-constant exception in class files.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/mongoose/**`, `src/shared/infrastructure/persistence/mongoose/**` · Src: [4], project: docs/architecture.md §4.3, project: docs/architecture.md §8.1, project: docs/architecture.md §8.3
- **[ARCH-SCRIPTS-ROOT-HOLDS-NO-ENTRY] No script sits directly at the scripts root** — No shell or entry script sits directly at the scripts root.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/**` · Src: project: docs/architecture.md §2.3, project: docs/scripts.md, project: scripts/README.md

## 3. Module wiring

- **[ARCH-PERSISTENCE-MODULE-OWNS-SCHEMA-ADAPTER-TOKEN] The persistence module owns schema, adapter and token** — Each persistence module owns its schema registration, domain repository token and adapter binding; feature modules register no schema directly.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/persistence/*-persistence.module.ts` · Src: [1], [2], project: docs/architecture.md §6.2, project: docs/architecture.md §6.4
- **[ARCH-CONTEXT-MODULE-CONTROLLERS-USE-CASES] The context module wires controllers and use cases only** — Each context module imports its persistence module and any consumer module, registers only its controllers and use cases, and exports only the providers consumed across a boundary.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/*.module.ts` · Src: [1], project: docs/architecture.md §6.2
- **[ARCH-USAGE-MODULE-SINGLE-PUBLISHED-REVERSE-DEPENDENCY] The usage module exposes exactly one published reverse dependency** — Each usage module exposes exactly one published reverse dependency, and the dependent context consumes that usage module rather than the provider's feature module.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/*-usage.module.ts` · Src: project: docs/architecture.md §5.2, project: docs/architecture.md §6.2
- **[ARCH-PLAIN-USE-CASE-PROVIDER-WIRING] Plain use cases use the documented provider wiring** — Every plain use case is registered through the documented provider helper, with its token array in constructor parameter order, no duplicate bare class registration and no mixing of decorator injection with the injector array.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/*.module.ts`, `src/shared/infrastructure/nest/helpers/**` · Src: [2], project: docs/architecture.md §6.3
- **[ARCH-CONTEXT-REGISTRATION-OWNERSHIP-UNIQUE] No context re-registers another context's schema, repository or token** — Consumers import the owning module or usage module; no module re-registers another context's schema, repository token or exported class, and every class token injected across a module boundary is exported by its owner.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/*.module.ts`, `src/contexts/*/infrastructure/persistence/*-persistence.module.ts` · Src: [1], project: docs/architecture.md §6.2, project: docs/architecture.md §6.3
- **[ARCH-MODULE-GRAPH-LAZY-FACTORY-CYCLE-FREE] The module graph avoids lazy references and factory cycles** — No lazy forward reference masks a boundary problem and no two factory providers depend on each other.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**`, `src/app/**` · Src: [1], project: docs/architecture.md §6.2, project: docs/architecture.md §6.3

## 4. Cross-context published surface

- **[ARCH-PUBLISHED-SURFACE-DEMAND-DRIVEN-REGISTERED] The published surface is demand-driven and registered** — A context publishes only documented publishable items that another context actually consumes; every new published item updates the documented register and per-layer allowlist in the same change, and no speculative export is added.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/contracts/**`, `src/contexts/*/application/use-cases/**` · Src: project: docs/architecture.md §5.1, project: docs/architecture.md §5.2, project: docs/architecture.md §12.3
- **[ARCH-CROSS-CONTEXT-IMPORTS-PUBLISHED-SURFACE] Cross-context imports stop at the published surface** — A consumer imports only the provider's documented published surface and never the provider's infrastructure, internal mappers, internal DTOs, ODM schemas or non-published application code; per-layer allowlists stay narrower than a context-wide grant.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/*/domain/**`, `src/contexts/*/application/**`, `src/contexts/*/infrastructure/**` · Src: [5], project: docs/architecture.md §3.2, project: docs/architecture.md §5.1, project: docs/architecture.md §12.1
- **[ARCH-PUBLISHED-USE-CASE-TYPE-EXCHANGE] Published use cases exchange only published types** — Published use cases accept and return only primitives and documented published types; no application command or internal type appears in the published contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**` · Src: project: docs/architecture.md §5.1
- **[ARCH-PUBLISHED-DOMAIN-TYPES-READ-ONLY-SNAPSHOTS] Published domain types are read-only snapshots** — A consumer never mutates or persists another context's entity; when only a subset is needed, a local read model is derived from the published type instead of importing the full entity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/**`, `src/contexts/*/application/**`, `src/contexts/*/infrastructure/**` · Src: project: docs/architecture.md §3.2, project: docs/architecture.md §5.1
- **[ARCH-CROSS-CONTEXT-PERSISTENCE-CONTRACT-USAGE] Cross-context persistence uses published persistence contracts** — Cross-context joins and reads use collection names, field names and status values from the documented published persistence contracts; they never hardcode those values or import the provider's schema or ODM mapper.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/contracts/persistence/**`, `src/contexts/*/infrastructure/persistence/**` · Src: project: docs/architecture.md §5.4
- **[ARCH-CONSUMER-OWNED-ERRORS-PUBLISHED-EXCEPTIONS] Errors are consumer-owned unless explicitly published** — A consumer defines its own rule errors in its domain and throws no unpublished provider error; only errors listed as published in the architecture guide cross a context boundary.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/errors/**` · Src: project: docs/architecture.md §5.3

## 5. Error placement and classification

- **[ARCH-DOMAIN-ERROR-IDENTITY-STRUCTURED-CONTEXT] Domain errors carry identity and structured context** — Every domain error inherits from the base error type, sets its own name, carries the structured context required by HTTP mapping, has a colocated spec, and depends on no HTTP framework or status code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/errors/**`, `src/contexts/question/domain/errors/**`, `src/contexts/question-theme/domain/errors/**` · Src: [3], project: docs/architecture.md §7.4, project: docs/architecture.md §8.1, project: docs/domain-logic.md
- **[ARCH-GLOBAL-EXCEPTION-MAPPING-SINGLE-COMPOSITION] Global exception mapping has one composition point** — Every controller, use-case and repository error is composed into an HTTP error by the global exception filter, the single owner of domain-error-to-HTTP mapping, is registered in the root module as the global filter, and no context, middleware or adapter duplicates that mapping.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/filters/global-exception/**`, `src/app/app.module.ts` · Src: [3], project: docs/architecture.md §4.6, project: docs/architecture.md §7.4

## 6. Test placement

Placement only: spec structure, per-file-type templates, mock and faketory factories, and acceptance step conventions are owned by `docs/unit-tests.md`, `docs/mocks.md`, `docs/faketories.md` and `docs/acceptance-tests.md`; read the relevant guide before judging a test file and do not duplicate its rules here.

- **[ARCH-SHARED-SCHEMA-PACKAGE-PURE-EXPORT-ENTRYPOINTS] Shared schema package exports only pure modules through explicit entrypoints** — The shared schemas package exports only documented pure artifacts; its entry points use explicit named exports with no wildcard re-export.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `packages/schemas/src/**`, `packages/schemas/package.json` · Src: [6], project: docs/architecture.md §11, project: AGENTS.md

## Sources

[1] NestJS — Modules: https://docs.nestjs.com/modules (fetched 2026-11-04)
[2] NestJS — Custom providers: https://docs.nestjs.com/fundamentals/custom-providers (fetched 2026-11-04)
[3] NestJS — Exception filters: https://docs.nestjs.com/exception-filters (fetched 2026-11-04)
[4] NestJS — MongoDB: https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04)
[5] eslint-plugin-import-x — no-restricted-paths: https://github.com/un-ts/eslint-plugin-import-x/blob/master/docs/rules/no-restricted-paths.md (fetched 2026-11-04)
[6] Node.js — Packages (`type`, `exports`, subpath imports): https://nodejs.org/api/packages.html (fetched 2026-11-04)
