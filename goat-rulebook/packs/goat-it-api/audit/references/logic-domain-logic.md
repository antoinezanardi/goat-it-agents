# LOGIC — Domain logic & data correctness

Correctness of the Goat It API domain across its bounded contexts and shared kernel: aggregate invariants, the boundary between write-time and read-time enforcement, the domain error model and its HTTP classification, repository contract guarantees, and cross-context consistency. Checks verify that the implementation matches the documented domain rules and architecture, and that the documented Known limitations are the only divergences.

**Decision doc:** `docs/domain-logic.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** schema shapes → DATA · query performance → PERF · validation of HTTP input → SEC/API · error HTTP mapping → API

## Contents

- [1. Question invariants](#1-question-invariants)
- [2. Question-theme invariants](#2-question-theme-invariants)
- [3. Write-time vs read-time enforcement](#3-write-time-vs-read-time-enforcement)
- [4. Error domain](#4-error-domain)
- [5. Repository contract correctness](#5-repository-contract-correctness)
- [6. Cross-context consistency](#6-cross-context-consistency)
- [Sources](#sources)

## 1. Question invariants

- **[LOGIC-CREATION-STATUS-DERIVED] Creation status is derived, never submitted** — Every creation operation derives its initial lifecycle state from domain rules; clients cannot submit or override it, and the only client-supplied input feeding the derivation is validated against the documented creation role contract.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/domain/rules/**`, `src/contexts/question/application/mappers/**`, `src/contexts/question/domain/constants/**` · Src: project: docs/domain-logic.md
- **[LOGIC-CARDINALITY-UNIQUENESS-SHARED-REFINEMENTS] Cardinality and uniqueness invariants use shared refinements** — Every bounded collection and exactly-one or unique-by-key rule uses the shared validation refinements without a hand-rolled duplicate and matches the documented bounds and keys.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/application/dto/question-creation/**`, `src/shared/application/dto/zod/refinements/**` · Src: [1], [6], project: docs/domain-logic.md
- **[LOGIC-BOUNDED-ARRAYS-BOUNDS-FORMAT-UNIQUENESS] Bounded arrays enforce bounds, item format and uniqueness** — Every bounded list validates its documented minimum and maximum, each item's documented format and value uniqueness through the shared validator.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/application/dto/zod/validators/**` · Src: [1], [6], project: docs/domain-logic.md
- **[LOGIC-STRING-LENGTH-CONSTANT-BOUNDS] String length bounds come from constants** — Every bounded string enforces the documented minimum and maximum from a single named constant on its creation shape.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/application/dto/question-creation/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-LOCALIZED-TEXT-SHARED-VALIDATOR] Localized text bounds use the shared localization validator** — Every localized field enforces the documented per-entry length bounds, per-locale item bounds and minimum locale coverage through the shared localization validator.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/localization/**` · Src: [1], [6], project: docs/domain-logic.md
- **[LOGIC-ANSWER-CORRECTNESS-ABSENT] No answer-correctness model** — Answers remain free text: no domain rule or validator compares answers or defines a correct-answer discriminator, so answer correctness stays a game-side concern outside the API.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/domain/rules/**`, `src/contexts/question/domain/types/**` · Src: project: docs/domain-logic.md
- **[LOGIC-DOMAIN-VALUE-LISTS-SINGLE-SOURCE] Domain value lists have one source** — Every closed value set is defined once in constants and consumed everywhere else; no hand-written copy exists in the domain, DTOs or schemas, and the sets match the documented lists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/infrastructure/persistence/mongoose/schemas/**` · Src: project: docs/domain-logic.md
- **[LOGIC-STATUS-TRANSITIONS-EXPLICIT-ENUMERATED] Status transitions are explicit and enumerated** — The only status transition implemented is the one recorded in the documented domain rules; no undocumented un-archive, re-activation or rejection path exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/archive-question/**`, `src/contexts/question/application/use-cases/**` · Src: project: docs/domain-logic.md

## 2. Question-theme invariants

- **[LOGIC-NATURAL-KEY-SHARED-VALIDATORS] Natural-key shape and length use shared validators** — Every natural key applies the shared format validator and enforces the documented minimum and maximum length from shared validator constants.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/string/**`, `src/contexts/question-theme/contracts/dto/zod/validators/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-NATURAL-KEY-DOUBLE-ENFORCED] Natural-key uniqueness is double-enforced** — Creation and modification check availability before writing, and a unique index catches concurrent writes; the persistence duplicate-key error maps to the owning domain's already-exists error rather than a raw HTTP 500, matching the documented unique keys.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question-theme/application/use-cases/create-question-theme/**`, `src/contexts/question-theme/application/use-cases/modify-question-theme/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**` · Src: [2], [4], project: docs/domain-logic.md
- **[LOGIC-CREATION-STATUS-FIXED] Creation status is fixed** — The creation contract fixes the initial status to the documented default; clients cannot submit a status on creation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/domain/constants/**`, `src/contexts/question-theme/domain/repositories/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-ARCHIVE-PROTECTION-PUBLISHED-COUNT] Archive protection uses the provider's published count** — Archiving a referenced document reads the live count through the published provider use case and rejects with the owning domain error when the resource is not eligible under the documented rule.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question-theme/application/use-cases/archive-question-theme/**`, `src/contexts/question-theme/domain/rules/**`, `src/contexts/question/application/use-cases/count-live-questions-by-theme-id/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-ELIGIBILITY-PREDICATES-DEFINED-ONCE] Overlapping eligibility predicates are defined once** — Where eligibility predicates overlap, each predicate has a single definition and every consumer references the predicate it requires, matching the documented definitions and consumers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §5.4
- **[LOGIC-REQUIRED-LOCALIZED-FIELDS-CREATION] Required localized fields are required on creation** — Every localized field the domain marks required is required by the creation contract, so the aggregate cannot be created without it, matching the documented required fields.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/dto/question-theme-creation/**` · Src: [1], project: docs/domain-logic.md

## 3. Write-time vs read-time enforcement

- **[LOGIC-UPDATE-WRITE-PATH-AUTHORITY] Schema validators are not the authority on updates** — For every invariant enforced by a persistence schema validator, the write path also enforces it or records why it cannot; no update pipeline relies on a schema validator that does not run on updates, and the concurrency limits are documented.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question/domain/rules/**`, `src/contexts/question/application/use-cases/question-theme-assignment/**` · Src: [1], [4], project: docs/domain-logic.md, project: docs/architecture.md §5.5
- **[LOGIC-WRITE-PATH-READ-CHECK-RULES] Every write path enforces its documented rules at read-check time** — Assignment rejects every condition listed in the documented domain rules from a prior read and performs the write as a single-document update; any race that can still violate a bound is recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/assign-theme-to-question/**`, `src/contexts/question/domain/rules/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-REMOVAL-WRITE-PATH-RULES] Removal write path enforces its documented rules** — Removal rejects every condition listed in the documented domain rules from a prior read, and the aggregate keeps its documented minimum at read-check time; any race that can still violate the minimum is recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/remove-theme-from-question/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-MODIFICATION-CONTRACT-CLOSED] The modification contract is closed** — A modification contract exposes only the fields the domain allows to change through that path; a disallowed field cannot be passed through the repository contract, matching the documented allowed fields.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/modify-question-theme-assignment/**`, `src/contexts/question/domain/repositories/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-CREATION-UPDATE-INVARIANT-PARITY] Creation and update paths agree on invariants** — Every write path enforces the same documented assignment invariants, including no duplicate theme identifiers and the documented theme-count bounds, without concurrent-write races.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/question-creation/**`, `src/contexts/question/application/use-cases/question-theme-assignment/**` · Src: [1], [6], project: docs/domain-logic.md
- **[LOGIC-DOCUMENTED-ABSENCES-CONFIRMED] Documented absences are real absences** — A limitation the domain documentation records as not implemented is absent from the implementation; no undocumented partial or alternate implementation exists.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question-theme/domain/rules/**` · Src: project: docs/domain-logic.md

## 4. Error domain

- **[LOGIC-DOMAIN-ERROR-ISOLATED-STRUCTURE] Domain errors have a canonical isolated structure** — Each domain error class sits alone in its documented error directory, inherits from the base error type, sets its own name, and carries the structured context its message needs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/errors/**`, `src/contexts/question-theme/domain/errors/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §7.4
- **[LOGIC-ERROR-CODES-DERIVED-CLASS-NAMES] Error codes derive from class names** — Every mapped domain error exposes a stable error code derived from its class name by stripping the error suffix and kebab-casing the remainder; error classes carry no hand-written code that could drift.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/shared/infrastructure/http/errors/helpers/**` · Src: [5], project: docs/architecture.md §7.4
- **[LOGIC-INTERNALS-EXCEPTION-LEAK-ABSENT] No internals leak through exceptions** — Only client-actionable domain errors and validation issues reach the client with their message; every unknown exception is logged and answered with a generic HTTP 500, so no infrastructure or persistence message leaves the API.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/app/filters/global-exception/**` · Src: [5], project: docs/architecture.md §7.4
- **[LOGIC-READBACK-ERRORS-500-TEST-LOCKED] Write/read-back errors are intentionally 500 and test-locked** — Every error class that signals a failed write or read-back is absent from the mapping table and its HTTP 500 behavior is asserted by automated tests, matching the documented class list.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/question/domain/errors/**` · Src: [5], project: docs/domain-logic.md, project: docs/architecture.md §7.4
- **[LOGIC-PUBLISHED-ERROR-SURFACE-CLOSED] The published error surface stays closed** — Consumers throw only errors the architecture records as published; every other provider error remains provider-owned and no consumer throws an unpublished provider error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/domain/errors/**`, `src/contexts/question/application/use-cases/create-question/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §5.3
- **[LOGIC-ERROR-CLASSES-CLASSIFIED] Every error class is classified** — Each domain error class is either mapped to a specific 4xx status in the global error composition or intentionally falls through to HTTP 500 with a one-line justification recorded in the documentation; no unclassified class exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/question/domain/errors/**`, `src/contexts/question-theme/domain/errors/**` · Src: [5], project: docs/architecture.md §7.4

## 5. Repository contract correctness

- **[LOGIC-PORTS-PURE-INTERFACES-TOKENS] Ports are pure interfaces with symbol tokens** — Repository ports are pure interfaces backed by symbol tokens and implemented by infrastructure adapters, and they never expose persistence documents or DTOs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/repositories/**`, `src/contexts/question-theme/domain/repositories/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §4.1
- **[LOGIC-READBACK-SEMANTICS-HOLD] Read-after-write semantics hold** — Successful write paths return a fully mapped entity after re-read, while a conditional write matching no document or a re-read finding none returns undefined and a failing re-read throws; callers re-evaluate the stored state to surface the blocking invariant or write error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/repositories/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [4], project: docs/domain-logic.md
- **[LOGIC-ASSIGNMENT-WRITE-ATOMICITY-GUARANTEE] Assignment writes state their real guarantee** — Each assignment write's documented guarantee matches its actual atomicity: an ordered multi-operation batch is atomic per operation but not per batch, while a single conditional update or update pipeline is atomic per document; the documentation records the guarantee and any tracked limitation.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [3], project: docs/architecture.md §5.5
- **[LOGIC-REPOSITORY-CONTRACTS-DOMAIN-TYPES] Repository contracts are pure domain types** — Repository contracts describe write input as pure domain types, carry no framework or persistence types and cannot be widened to let callers bypass domain rules.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/repositories/**`, `src/contexts/question-theme/domain/repositories/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-CROSS-CONTEXT-PERSISTENCE-CONTRACTS] Cross-context persistence uses published contracts** — Cross-context reads use the published persistence contracts for collection and usage field names; no persistence pipeline hardcodes another context's collection or field names.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question/contracts/persistence/**`, `src/contexts/question-theme/contracts/persistence/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §5.4

## 6. Cross-context consistency

- **[LOGIC-CROSS-CONTEXT-READ-ONLY-CALLS] Cross-context calls stay read-only** — Cross-context calls are read-only validation or query calls with no distributed transaction; each write invariant is enforced by the context that writes the aggregate, and every documented cross-context race is covered by a test.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/**`, `src/contexts/question-theme/application/use-cases/**` · Src: project: docs/architecture.md §5.5, project: docs/domain-logic.md
- **[LOGIC-CREATION-REFERENCE-PUBLISHED-USE-CASE] Creation validates references through the published use case** — Creation loads every referenced document in one call through the provider's published batch lookup and rejects with the documented domain error when any referenced document is ineligible.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/create-question/**`, `src/contexts/question-theme/application/use-cases/get-question-themes-by-ids-or-throw/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-SHARED-KERNEL-DEDUPLICATION] No logic duplication across contexts** — Shared domain value objects and rules such as locale, localization and limits live once in the shared kernel and are imported by both contexts; neither context re-implements a shared rule locally.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/domain/value-objects/locale/**`, `src/contexts/question/domain/**`, `src/contexts/question-theme/domain/**` · Src: [1], project: docs/architecture.md §4.5
- **[LOGIC-CONSUMERS-PUBLISHED-PREDICATES] Consumers use published predicates, not provider policies** — Consumers call pure published predicates or helpers and never another context's throwing provider policies, so consumer behavior does not depend on provider error semantics.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/**`, `src/contexts/question-theme/application/use-cases/**` · Src: project: docs/architecture.md §5.2

## Sources

[1] Microsoft — Designing validations in the domain model layer: https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/domain-model-layer-validations (fetched 2026-11-04)
[2] MongoDB — Unique Indexes: https://www.mongodb.com/docs/manual/core/index-unique/ (fetched 2026-11-04)
[3] Mongoose — Model.bulkWrite(): https://mongoosejs.com/docs/api/model.html#Model_bulkWrite (fetched 2026-11-04)
[4] Mongoose — Schemas (guide): https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[5] NestJS — Exception filters: https://docs.nestjs.com/exception-filters (fetched 2026-11-04)
[6] Zod — API reference: https://zod.dev/api (fetched 2026-11-04)
