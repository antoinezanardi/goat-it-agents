# ARCH — Architecture & design

Conformance of the repository to its canonical architecture guide: where each file of the Nuxt 4 + Nitro quiz game lives, how it is named, which companions it carries, which runtime boundary it may depend on, who owns and mutates Pinia state, how cohesive and coupled the units are, whether domain rules exist once, whether the module graph is free of cycles and orphans, and how architecture decisions and named exceptions are recorded. Named exceptions in the architecture guide are documented decisions and resolve to DECIDED.

The professional bar is a codebase where placement, naming, dependency direction and state ownership are predictable from the guide alone, boundaries are enforced by tooling rather than by review memory, and every deviation traces to a recorded decision.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** TypeScript strictness, lint health, dead exports, complexity metrics, code duplication tooling, symbol naming, aliases and barrels, composable return-type annotations, JSDoc, prop mutation and Vue SFC rules → CODE · docs drift and general documentation structure → DOCS · framework API correctness (Pinia setup-store returns, no `readonly()`, `useStore()` before `await`, `useRequestFetch`, Nuxt discovery options) → STACK · cancellation primitive, timeouts, superseded handling and upstream DTO strictness → REL · game state machine and async ordering → LOGIC · Vitest project setup, mock registration and coverage → TEST · agent, skill and command files → AGENT. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. File placement and naming](#1-file-placement-and-naming)
- [2. Layering and dependency direction](#2-layering-and-dependency-direction)
- [3. State ownership](#3-state-ownership)
- [4. Cohesion](#4-cohesion)
- [5. Duplicated domain rules](#5-duplicated-domain-rules)
- [Sources](#sources)

## 1. File placement and naming

- **[ARCH-SPEC-SUFFIX-MATCHES-PROJECT] Spec suffix matches its test project** — Each unit spec sits beside its source and keeps the routing suffix of its artifact, so it runs in the test project the documented architecture assigns to that artifact kind.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**/*.store.spec.ts`, `app/repositories/**/*.repository.spec.ts`, `configs/vitest/**` · Src: project: docs/architecture.md §8.1, project: AGENTS.md
- **[ARCH-HANDLER-UNITS-NEVER-ROUTES] Handler units never become routes** — Server handler units located beside route and plugin entrypoints are never registered as routes themselves.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/api/**`, `server/routes/**`, `server/plugins/**`, `server/middleware/**`, `app/plugins/**`, `sentry.*.config.ts` · Src: project: docs/architecture.md §6.1, project: docs/architecture.md §6.3, project: docs/architecture.md §4.7, project: docs/architecture.md §5

## 2. Layering and dependency direction

- **[ARCH-SHARED-SCRIPTS-RUNTIME-NEUTRAL] Shared and scripts stay runtime-neutral** — Shared modules import no app, server, framework or UI dependency and use no browser or DOM global, and script files import no project alias and no module of the app, server or shared roots.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `shared/**` · Src: [2], project: docs/architecture.md §2, project: docs/architecture.md §5
- **[ARCH-APP-CALLS-INTERNAL-API-ONLY] App calls only internal API routes** — No app module calls the external upstream API; only repositories call the internal API routes, and components and pages never import a repository nor call the internal API routes directly.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/repositories/**`, `app/**` · Src: project: docs/architecture.md §2, project: docs/architecture.md §4.4
- **[ARCH-THIN-REPOSITORIES-MAPPED-DTOS] Repositories stay thin and DTOs are mapped on the server** — Repositories accept an injected fetch dependency and contain no framework composable call, no UI logic and no DTO-to-domain mapping, and server handlers convert upstream DTOs only through pure mapper functions of the documented mapper location.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/repositories/**` · Src: project: docs/architecture.md §4.4, project: AGENTS.md

## 3. State ownership

- **[ARCH-STORES-PRESENTATION-AGNOSTIC] Stores are presentation-agnostic** — Store modules use no toast, i18n, overlay, router, component or DOM API and surface async failures only through the returned result, so the caller owns the user feedback.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**` · Src: [1], project: docs/architecture.md §4.3
- **[ARCH-STORE-STATE-CHANGES-VIA-ACTIONS] Store state changes only through actions** — No component, page or composable assigns, mutates in place or patches store state; every change goes through an action of the owning store.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/components/**`, `app/pages/**`, `app/composables/**` · Src: [1], project: docs/architecture.md §4.1, project: docs/architecture.md §4.2, project: docs/architecture.md §4.3
- **[ARCH-ASYNC-ACTIONS-RETURN-ASYNCRESULT] Async store actions return the shared result type** — Every async store action returns the shared discriminated result type so the caller decides how to surface the failure, and fetch statuses and loading flags are exposed as read-only getters.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `shared/types/async-result.types.ts` · Src: project: docs/architecture.md §4.3

## 4. Cohesion

- **[ARCH-ONE-STORE-PER-ENTITY] One store per file and per entity** — Each store file defines exactly one setup store (no option syntax or string-literal id) with a unique identifier from the central identifier enum, the store owns a single domain entity, and it stays within the documented store size budgets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `app/stores/store.enums.ts`, `app/stores/**/*.store.ts` · Src: [1], project: docs/architecture.md §3, project: docs/architecture.md §4.3, project: AGENTS.md
- **[ARCH-SHARED-ROOT-PLACEMENT-EXCEPTIONS] The runtime-shared root keeps only shared owners** — A runtime-neutral helper with one consumer may stay in the runtime-shared root, and contracts used only by the application never move to it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.constants.ts`, `app/**/*.types.ts`, `shared/**` · Src: project: docs/architecture.md §1, project: docs/architecture.md §3.1, project: docs/architecture.md §5

## 5. Duplicated domain rules

- **[ARCH-UPSTREAM-CONTRACT-REUSED] Upstream contract is reused, not copied** — No module redefines a schema, DTO type or domain constant exported by the upstream contract package; server code validates upstream data with its schemas and app code imports its constants.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**`, `app/**`, `shared/**` · Src: project: docs/architecture.md §2, project: docs/architecture.md §6.1, project: AGENTS.md

## Sources

[1] Pinia — Defining a Store — https://pinia.vuejs.org/core-concepts/ — fetched 2026-10-31 (v3.x docs)
[2] dependency-cruiser — Rules reference — https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md — fetched 2026-10-31 (main)
