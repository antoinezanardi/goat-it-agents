# ARCH — Architecture & design

Conformance of the repository to its canonical architecture guide: where each file of the Nuxt 4 + Nitro quiz game lives, how it is named, which companions it carries, which runtime boundary it may depend on, who owns and mutates Pinia state, how cohesive and coupled the units are, whether domain rules exist once, whether the module graph is free of cycles and orphans, and how architecture decisions and named exceptions are recorded. Named exceptions in the architecture guide are documented decisions and resolve to DECIDED.

The professional bar is a codebase where placement, naming, dependency direction and state ownership are predictable from the guide alone, boundaries are enforced by tooling rather than by review memory, and every deviation traces to a recorded decision. Platinum aims (section 9) add decision-log and fitness-check targets beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** TypeScript strictness, lint health, dead exports, complexity metrics, code duplication tooling, symbol naming, aliases and barrels, composable return-type annotations, JSDoc, prop mutation and Vue SFC rules → CODE · docs drift and general documentation structure → DOCS · framework API correctness (Pinia setup-store returns, no `readonly()`, `useStore()` before `await`, `useRequestFetch`, Nuxt discovery options) → STACK · cancellation primitive, timeouts, superseded handling and upstream DTO strictness → REL · game state machine and async ordering → LOGIC · Vitest project setup, mock registration and coverage → TEST · agent, skill and command files → AGENT. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Conformance](#1-conformance)
- [2. Dependency direction](#2-dependency-direction)
- [3. State ownership](#3-state-ownership)
- [4. Cohesion](#4-cohesion)
- [5. Coupling](#5-coupling)
- [6. Duplicated domain rules](#6-duplicated-domain-rules)
- [7. Cycles and orphan files](#7-cycles-and-orphan-files)
- [8. Decision records](#8-decision-records)
- [9. Platinum aims](#9-platinum-aims)
- [Sources](#sources)

## 1. Conformance

- **[ARCH-PLACEMENT-FOLLOWS-DECISION-TREE] Placement follows the decision tree** — Every added or moved file sits where the documented placement decision tree puts it, with source and spec as siblings in the owning unit directory and no catch-all bucket directory.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**`, `server/**`, `shared/**` · Src: project: docs/architecture.md §1, project: docs/architecture.md §2
- **[ARCH-FILENAME-ENCODES-ARTIFACT-KIND] Filename encodes the artifact kind** — Every file name follows the documented naming form for its artifact kind, and domain directory names follow the documented singular or plural convention.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/**`, `server/utils/**`, `shared/**` · Src: project: docs/architecture.md §3
- **[ARCH-SPEC-SUFFIX-MATCHES-PROJECT] Spec suffix matches its test project** — Each unit spec sits beside its source and keeps the routing suffix of its artifact, so it runs in the test project the documented architecture assigns to that artifact kind.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**/*.store.spec.ts`, `app/repositories/**/*.repository.spec.ts`, `configs/vitest/**` · Src: project: docs/architecture.md §8.1, project: AGENTS.md
- **[ARCH-CONTRACT-COMPONENTS-TYPES-COMPANION] Contract-bearing units have a types companion** — Every component that declares props, emits, slots or exposed members, and every handler with a request or response contract, defines that contract in a colocated types companion, and a contract-free component has none.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.types.ts`, `app/components/**/*.vue` · Src: project: docs/architecture.md §4.1, project: docs/architecture.md §8.1
- **[ARCH-NARROWEST-PRODUCTION-OWNER] Types, constants and helpers sit at their narrowest owner** — A type, constant or helper sits beside its only production consumer and moves to the narrowest common domain root only when two or more production units consume it; test-only imports never justify the move, a runtime-neutral helper with one consumer may stay in the runtime-shared root, and contracts used only by the application never move to it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.constants.ts`, `app/**/*.types.ts`, `shared/**` · Src: project: docs/architecture.md §1, project: docs/architecture.md §3.1, project: docs/architecture.md §5
- **[ARCH-THIN-FRAMEWORK-ENTRYPOINTS] Framework entrypoints stay thin** — Route wrappers, plugins, middleware and monitoring bootstrap files hold only registration, dispatch or lifecycle glue and delegate behavior to covered units, and handler units never become routes.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/api/**`, `server/routes/**`, `server/plugins/**`, `server/middleware/**`, `app/plugins/**`, `sentry.*.config.ts` · Src: project: docs/architecture.md §6.1, project: docs/architecture.md §6.3, project: docs/architecture.md §4.7, project: docs/architecture.md §5
- **[ARCH-LAYER-CATEGORY-MATCHES-RESPONSIBILITY] Layer category matches responsibility** — Each composable and utility sits in the layer category the documented architecture assigns to its responsibility, and composable directories contain only composables.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**`, `app/utils/**` · Src: project: docs/architecture.md §4.2, project: docs/architecture.md §4.5
- **[ARCH-REGISTRATIONS-SURVIVE-MOVES] Framework registrations survive moves** — After a page, layout or component move, the built app serves the same public paths, resolves the same layouts and renders content components under the name used by the Markdown content.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: project: docs/architecture.md §2, project: docs/architecture.md §4.1, project: docs/architecture.md §4.6

## 2. Dependency direction

- **[ARCH-RUNTIME-BOUNDARIES-ENFORCED] Cross-runtime boundaries hold and are enforced** — No app module imports server code and no server module imports app code, and each cross-runtime boundary is enforced by a tool rule at error level or explicitly listed in the architecture guide as enforced by convention and review only.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**` · Src: [3], [4], project: docs/architecture.md §2
- **[ARCH-SHARED-SCRIPTS-RUNTIME-NEUTRAL] Shared and scripts stay runtime-neutral** — Shared modules import no app, server, framework or UI dependency and use no browser or DOM global, and script files import no project alias and no module of the app, server or shared roots.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `shared/**` · Src: [4], project: docs/architecture.md §2, project: docs/architecture.md §5
- **[ARCH-APP-CALLS-INTERNAL-API-ONLY] App calls only internal API routes** — No app module calls the external upstream API; only repositories call the internal API routes, and components and pages never import a repository nor call the internal API routes directly.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/repositories/**`, `app/**` · Src: project: docs/architecture.md §2, project: docs/architecture.md §4.4
- **[ARCH-THIN-REPOSITORIES-MAPPED-DTOS] Repositories stay thin and DTOs are mapped on the server** — Repositories accept an injected fetch dependency and contain no framework composable call, no UI logic and no DTO-to-domain mapping, and server handlers convert upstream DTOs only through pure mapper functions of the documented mapper location.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/repositories/**` · Src: project: docs/architecture.md §4.4, project: AGENTS.md

## 3. State ownership

- **[ARCH-STORES-PRESENTATION-AGNOSTIC] Stores are presentation-agnostic** — Store modules use no toast, i18n, overlay, router, component or DOM API and surface async failures only through the returned result, so the caller owns the user feedback.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/**` · Src: [2], project: docs/architecture.md §4.3
- **[ARCH-STORE-STATE-CHANGES-VIA-ACTIONS] Store state changes only through actions** — No component, page or composable assigns, mutates in place or patches store state; every change goes through an action of the owning store.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/components/**`, `app/pages/**`, `app/composables/**` · Src: [2], project: docs/architecture.md §4.1, project: docs/architecture.md §4.2, project: docs/architecture.md §4.3
- **[ARCH-ASYNC-ACTIONS-RETURN-ASYNCRESULT] Async store actions return the shared result type** — Every async store action returns the shared discriminated result type so the caller decides how to surface the failure, and fetch statuses and loading flags are exposed as read-only getters.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `shared/types/async-result.types.ts` · Src: project: docs/architecture.md §4.3
- **[ARCH-PRESENTATION-CHILDREN-PROPS-EMITS] Presentation children use props and emits** — A presentation child receives displayed data through props and reports user intent through emits, and only feature-owning components read store or shared-state domain composables, with no pass-through prop chain created solely to hide a store read.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**` · Src: project: docs/architecture.md §4.1

## 4. Cohesion

- **[ARCH-UNIT-SIZE-BUDGETS] Components and composables respect size budgets** — No component, composable or composable return surface exceeds the documented size budgets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue`, `app/pages/**/*.vue` · Src: [1], [7], project: docs/architecture.md
- **[ARCH-ONE-STORE-PER-ENTITY] One store per file and per entity** — Each store file defines exactly one store with a unique identifier from the central identifier enum, the store owns a single domain entity, and it stays within the documented store size budgets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `app/stores/store.enums.ts` · Src: [2], project: docs/architecture.md §3, project: docs/architecture.md §4.3

## 5. Coupling

- **[ARCH-NO-UI-LEAKAGE-ACROSS-LAYERS] No UI leakage across layers** — Presentation concerns for domain values (icons, colors, labels, style classes) live only in the UI layer or the consuming component, domain and runtime-neutral helpers stay free of them, and components and pages reference no upstream DTO type.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/utils/ui/**`, `shared/**`, `app/utils/domain/**` · Src: project: docs/architecture.md §3.1, project: docs/architecture.md §5

## 6. Duplicated domain rules

- **[ARCH-ONE-SOURCE-PER-DOMAIN-RULE] One source per domain rule and constant** — Each domain invariant and each value used by both app and server is defined once in its documented shared or owning location and imported by every consumer, with no identical literal repeated across runtimes.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `shared/schemas/**`, `shared/utils/helpers/**` · Src: [1], project: docs/architecture.md §2, project: docs/architecture.md §5
- **[ARCH-UPSTREAM-CONTRACT-REUSED] Upstream contract is reused, not copied** — No module redefines a schema, DTO type or domain constant exported by the upstream contract package; server code validates upstream data with its schemas and app code imports its constants.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**`, `app/**`, `shared/**` · Src: project: docs/architecture.md §2, project: docs/architecture.md §6.1, project: AGENTS.md

## 7. Cycles and orphan files

- **[ARCH-NO-CYCLES-ORPHANS-TOOLING] No cycles or orphans, and the tooling exists** — The project module graph has no runtime import cycle (type-only cycles tolerated) and no unreachable production module, and any adopted cycle or orphan tool is configured to fail on both.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**`, `server/**`, `shared/**` · Src: [4], [5], [6]

## 8. Decision records

- **[ARCH-DEVIATIONS-RECORDED-AS-DECISIONS] Deviations and new boundaries are decided, not invented** — Every placement that departs from the guide matches a named exception or recorded decision, every new root folder, layer category, import alias or test project arrives with an approved design and the matching guide update in the same change, and any decision log uses a standard record template with status and date.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/layouts/**`, `app/i18n/specs/**`, `docs/architecture.md` · Src: [8], [9], project: docs/architecture.md §4.5, project: docs/architecture.md §4.6, project: docs/architecture.md §8.1

## 9. Platinum aims

- **[ARCH-AIM-DECISION-LOG-MAINTAINED] Architecture decision log maintained** — Every significant architecture decision has a dated record following a standard template, and a superseded record stays in the log with a link to its replacement.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Look: `docs/architecture.md` · Src: [8], [9], project: docs/architecture.md
- **[ARCH-AIM-FITNESS-CHECKS-BLOCKING] Architecture fitness checks block the build** — The dependency-direction, cycle and orphan checks run on every change and fail the build on violation, with no baseline of tolerated violations.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `.github/workflows/**`, `configs/**`, `package.json` · Src: [3], [4], [6]

## Sources

[1] Refactoring Guru — Code Smells catalog — https://refactoring.guru/refactoring/smells — fetched 2026-10-31 (2014–2026)
[2] Pinia — Defining a Store — https://pinia.vuejs.org/core-concepts/ — fetched 2026-10-31 (v3.x docs)
[3] dependency-cruiser — README — https://github.com/sverweij/dependency-cruiser — fetched 2026-10-31 (main)
[4] dependency-cruiser — Rules reference — https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md — fetched 2026-10-31 (main)
[5] dependency-cruiser — configs/recommended.cjs — https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/configs/recommended.cjs — fetched 2026-10-31 (main)
[6] Knip — Issue Types — https://knip.dev/reference/issue-types — fetched 2026-10-31 (knip v6)
[7] Vue.js — Composables — https://vuejs.org/guide/reusability/composables.html — fetched 2026-10-31 (Vue 3 docs)
[8] ADR GitHub organization — homepage — https://adr.github.io/ — fetched 2026-10-31 (current)
[9] ADR GitHub organization — ADR Templates — https://adr.github.io/adr-templates/ — fetched 2026-10-31 (updated 2026-07-07)
