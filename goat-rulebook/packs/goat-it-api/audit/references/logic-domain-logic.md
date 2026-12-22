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
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/application/dto/question-creation/**`, `src/shared/application/dto/zod/refinements/**` · Src: [1], [4], project: docs/domain-logic.md
- **[LOGIC-BOUNDED-ARRAYS-BOUNDS-FORMAT-UNIQUENESS] Bounded arrays enforce bounds, item format and uniqueness** — Every bounded list validates its documented minimum and maximum, each item's documented format and value uniqueness through the shared validator.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/application/dto/zod/validators/**` · Src: [1], [4], project: docs/domain-logic.md
- **[LOGIC-STRING-LENGTH-CONSTANT-BOUNDS] String length bounds come from constants** — Every bounded string enforces the documented minimum and maximum from a single named constant on its creation shape.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question/application/dto/question-creation/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-LOCALIZED-TEXT-SHARED-VALIDATOR] Localized text bounds use the shared localization validator** — Every localized field enforces the documented per-entry length bounds, per-locale item bounds and minimum locale coverage through the shared localization validator.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/localization/**` · Src: [1], [4], project: docs/domain-logic.md
- **[LOGIC-ANSWER-CORRECTNESS-ABSENT] No answer-correctness model** — Answers remain free text: no domain rule or validator compares answers or defines a correct-answer discriminator, so answer correctness stays a game-side concern outside the API.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/domain/rules/**`, `src/contexts/question/domain/types/**` · Src: project: docs/domain-logic.md
- **[LOGIC-STATUS-TRANSITIONS-EXPLICIT-ENUMERATED] Status transitions are explicit and enumerated** — The only status transition implemented is the one recorded in the documented domain rules; no undocumented un-archive, re-activation or rejection path exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/archive-question/**`, `src/contexts/question/application/use-cases/**` · Src: project: docs/domain-logic.md

## 2. Question-theme invariants

- **[LOGIC-NATURAL-KEY-SHARED-VALIDATORS] Natural-key shape and length use shared validators** — Every natural key applies the shared format validator and enforces the documented minimum and maximum length from shared validator constants.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/string/**`, `src/contexts/question-theme/contracts/dto/zod/validators/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-NATURAL-KEY-DOUBLE-ENFORCED] Natural-key uniqueness is double-enforced** — Every natural key the domain requires unique is checked for availability on creation and modification and carries a unique index from the documented data-model inventory, so concurrent writes cannot both succeed; the duplicate-key error maps to the owning domain's already-exists error and the losing write receives the documented conflict response, never a raw HTTP 500.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question-theme/application/use-cases/create-question-theme/**`, `src/contexts/question-theme/application/use-cases/modify-question-theme/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**`, `src/contexts/question-theme/application/use-cases/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/**`, `src/shared/infrastructure/persistence/mongoose/constants/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [2], [3], [5], [6], project: docs/domain-logic.md, project: docs/performance.md, project: docs/data-model.md
- **[LOGIC-CREATION-STATUS-FIXED] Creation status is fixed** — The creation contract fixes the initial status to the documented default; clients cannot submit a status on creation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/domain/constants/**`, `src/contexts/question-theme/domain/repositories/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-ARCHIVE-PROTECTION-PUBLISHED-COUNT] Archive protection uses the provider's published count** — Archiving a referenced document reads the live count through the published provider use case and rejects with the owning domain error while any live referrer exists under the documented eligibility rule, so terminal states do not block archiving.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question-theme/application/use-cases/archive-question-theme/**`, `src/contexts/question-theme/domain/rules/**`, `src/contexts/question/application/use-cases/count-live-questions-by-theme-id/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [1], [7], project: docs/domain-logic.md, project: docs/data-model.md, project: docs/architecture.md §5.4
- **[LOGIC-ELIGIBILITY-PREDICATES-DEFINED-ONCE] Overlapping eligibility predicates are defined once** — Where eligibility predicates overlap, each predicate has a single definition and every consumer references the predicate it requires, matching the documented definitions and consumers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §5.4
- **[LOGIC-REQUIRED-LOCALIZED-FIELDS-CREATION] Required localized fields are required on creation** — Every localized field the domain marks required is required by the creation contract, so the aggregate cannot be created without it, matching the documented required fields.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/dto/question-theme-creation/**` · Src: [1], project: docs/domain-logic.md

## 3. Write-time vs read-time enforcement

- **[LOGIC-UPDATE-WRITE-PATH-AUTHORITY] Schema validators are not the authority on updates** — For every invariant enforced by a persistence schema validator, the write path also enforces it or records why it cannot; no update pipeline relies on a schema validator that does not run on updates, and the concurrency limits are documented.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question/domain/rules/**`, `src/contexts/question/application/use-cases/question-theme-assignment/**` · Src: [1], [3], project: docs/domain-logic.md, project: docs/architecture.md §5.5
- **[LOGIC-WRITE-PATH-READ-CHECK-RULES] Every write path enforces its documented rules at read-check time** — Assignment rejects every condition listed in the documented domain rules from a prior read and performs the write as a single-document update; any race that can still violate a bound is recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/assign-theme-to-question/**`, `src/contexts/question/domain/rules/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-REMOVAL-WRITE-PATH-RULES] Removal write path enforces its documented rules** — Removal rejects every condition listed in the documented domain rules from a prior read, and the aggregate keeps its documented minimum at read-check time; any race that can still violate the minimum is recorded as a documented limitation.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/remove-theme-from-question/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-MODIFICATION-CONTRACT-CLOSED] The modification contract is closed** — A modification contract exposes only the fields the domain allows to change through that path; a disallowed field cannot be passed through the repository contract, matching the documented allowed fields.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/modify-question-theme-assignment/**`, `src/contexts/question/domain/repositories/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-CREATION-UPDATE-INVARIANT-PARITY] Creation and update paths agree on invariants** — Every write path enforces the same documented assignment invariants, including no duplicate theme identifiers and the documented theme-count bounds, without concurrent-write races.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/question-creation/**`, `src/contexts/question/application/use-cases/question-theme-assignment/**` · Src: [1], [4], project: docs/domain-logic.md

## 4. Error domain

- **[LOGIC-PUBLISHED-ERROR-SURFACE-CLOSED] The published error surface stays closed** — Consumers throw only errors the architecture records as published; every other provider error remains provider-owned and no consumer throws an unpublished provider error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/domain/errors/**`, `src/contexts/question/application/use-cases/create-question/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §5.3

## 5. Repository contract correctness

- **[LOGIC-PORTS-PURE-INTERFACES-TOKENS] Ports are pure interfaces with symbol tokens** — Repository ports are pure interfaces backed by symbol tokens and implemented by infrastructure adapters, and they never expose persistence documents or DTOs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/repositories/**`, `src/contexts/question-theme/domain/repositories/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §4.1
- **[LOGIC-READBACK-SEMANTICS-HOLD] Read-after-write semantics hold** — Successful write paths return a fully mapped entity after re-read, while a conditional write matching no document or a re-read finding none returns undefined and a failing re-read throws; callers re-evaluate the stored state to surface the blocking invariant or write error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/repositories/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [3], project: docs/domain-logic.md
- **[LOGIC-REPOSITORY-CONTRACTS-DOMAIN-TYPES] Repository contracts are pure domain types** — Repository contracts describe write input as pure domain types, carry no framework or persistence types and cannot be widened to let callers bypass domain rules.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/domain/repositories/**`, `src/contexts/question-theme/domain/repositories/**` · Src: [1], project: docs/domain-logic.md
- **[LOGIC-CROSS-CONTEXT-PERSISTENCE-CONTRACTS] Cross-context persistence uses published contracts** — Cross-context reads use the published persistence contracts for collection and usage field names; no persistence pipeline hardcodes another context's collection or field names.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question/contracts/persistence/**`, `src/contexts/question-theme/contracts/persistence/**` · Src: project: docs/domain-logic.md, project: docs/architecture.md §5.4

## 6. Cross-context consistency

- **[LOGIC-CROSS-CONTEXT-READ-ONLY-CALLS] Cross-context calls stay read-only** — Cross-context calls are read-only validation or query calls with no distributed transaction; each write invariant is enforced by the context that writes the aggregate, and every documented cross-context race is covered by a test.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/**`, `src/contexts/question-theme/application/use-cases/**` · Src: project: docs/architecture.md §5.5, project: docs/domain-logic.md
- **[LOGIC-CREATION-REFERENCE-PUBLISHED-USE-CASE] Referencing writes validate through published use cases** — Every write that references another document (creation and assignment) validates its existence and eligibility in one call through the provider's published surface, rejecting with the documented domain error; the rule is owned by the writing context and no database foreign key is assumed.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/create-question/**`, `src/contexts/question-theme/application/use-cases/get-question-themes-by-ids-or-throw/**`, `src/contexts/question/application/use-cases/**`, `src/contexts/question/domain/rules/**`, `src/contexts/question-theme/domain/rules/**`, `src/contexts/question-theme/application/use-cases/**` · Src: [1], [8], [3], [7], project: docs/domain-logic.md, project: docs/architecture.md §5.3, project: docs/architecture.md §5.5
- **[LOGIC-SHARED-KERNEL-DEDUPLICATION] No logic duplication across contexts** — Shared domain value objects and rules such as locale, localization and limits live once in the shared kernel and are imported by both contexts; neither context re-implements a shared rule locally.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/domain/value-objects/locale/**`, `src/contexts/question/domain/**`, `src/contexts/question-theme/domain/**` · Src: [1], project: docs/architecture.md §4.5
- **[LOGIC-CONSUMERS-PUBLISHED-PREDICATES] Consumers use published predicates, not provider policies** — Consumers call pure published predicates or helpers and never another context's throwing provider policies, so consumer behavior does not depend on provider error semantics.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/**`, `src/contexts/question-theme/application/use-cases/**` · Src: project: docs/architecture.md §5.2

## Sources

[1] Microsoft — Designing validations in the domain model layer: https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/domain-model-layer-validations (fetched 2026-11-04)
[2] MongoDB — Unique Indexes: https://www.mongodb.com/docs/manual/core/index-unique/ (fetched 2026-11-04)
[3] Mongoose — Schemas (guide): https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[4] Zod — API reference: https://zod.dev/api (fetched 2026-11-04)
[5] MongoDB — Unique indexes — https://www.mongodb.com/docs/manual/core/index-unique/ — fetched 2026-11-04 (current docs)
[6] MongoDB — Indexes: https://www.mongodb.com/docs/manual/indexes/ (fetched 2026-11-04)
[7] MongoDB — Data Modeling: https://www.mongodb.com/docs/manual/data-modeling/ (fetched 2026-11-04)
[8] MongoDB — Atomicity and Transactions: https://www.mongodb.com/docs/manual/core/write-operations-atomicity/ (fetched 2026-11-04)
