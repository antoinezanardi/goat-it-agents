# CODE — Code quality & conventions

Code-quality conformance of the repository's source: compiler strictness, type-safety conventions, function and class conventions, naming, exports and imports, constants and magic values, dead-code hygiene, lint governance, error handling, documentation comments and repository-script quality. The bar is the documented conventions: a violation is a finding even when the code works, while deterministic lint enforcement verifies coverage in the same change rather than being restated as a duplicate checklist rule.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** file placement, companions, dependency direction, module wiring and duplicated domain rules → ARCH · framework API misuse (NestJS DI runtime, Fastify, Mongoose, Zod/nestjs-zod, SWC build) → STACK · test strategy, assertions, coverage and mutation → TEST · docs drift → DOCS · unused or undeclared dependencies → SUP · log content and PII → PRIV/OPS · timeout and retry semantics → REL · CI job wiring → CICD · agent and skill files → AGENT

## Contents

- [1. Type safety](#1-type-safety)
- [2. Function and class conventions](#2-function-and-class-conventions)
- [3. Naming](#3-naming)
- [4. Lint governance](#4-lint-governance)
- [5. Error handling](#5-error-handling)
- [6. Repository script quality](#6-repository-script-quality)
- [7. Exports and imports](#7-exports-and-imports)
- [8. Documentation comments](#8-documentation-comments)
- [Sources](#sources)

## 1. Type safety

- **[CODE-CLOSED-SETS-CONSTANT-LITERALS] Closed sets are constant literals or objects, not enums** — Every closed set is an exported constant literal or object, and every closed value list is an exported upper-case constant array; no enum declaration exists in source and the documented enum-ban rules stay at error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [1], [2], project: AGENTS.md
- **[CODE-SWITCH-EXHAUSTIVENESS-RULE-KEPT] The exhaustiveness rule stays available** — The switch exhaustiveness lint rule stays available for legacy switches under review.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/flat-configs/eslint-global.flat-config.ts`, `src/**/*.ts` · Src: [4], [3], project: AGENTS.md

## 2. Function and class conventions

- **[CODE-INJECTED-DEPENDENCIES-READONLY-PARAMETERS] Injected dependencies are readonly constructor parameters** — Every injected dependency is declared as a private readonly constructor parameter and never assigned in the constructor body; parameter properties allow only that documented form.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [1], project: AGENTS.md

## 3. Naming

- **[CODE-CRUD-VERB-VOCABULARY] CRUD operations use the documented verb vocabulary** — Every operation name uses the documented CRUD verb vocabulary; prohibited update and hard-delete verbs are absent from use cases, commands, repository methods and route handlers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**`, `src/contexts/*/domain/repositories/**` · Src: project: AGENTS.md, project: docs/architecture.md §8.1

## 4. Lint governance

- **[CODE-DISABLE-DIRECTIVE-NAMESPACE-FORM] Disable directives use the documented rule namespace form** — Every lint-disable comment names rules with the documented namespaced form and never uses a prefix incompatible with the primary linter, so the directive applies identically in both lint engines.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [2], project: AGENTS.md
- **[CODE-SECONDARY-LINTER-INVENTORY-CHECK] The secondary-linter inventory check passes** — The corresponding secondary-linter rule-inventory check passes.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [2], project: scripts/checks/lint/check-oxlint-rules/check-oxlint-rules.ts
- **[CODE-LINTER-BRIDGE-ORDER] The linter bridge order is fixed** — The lint entry configuration bridges the primary linter config after the project configs, composes package-boundary blocks after that bridge, runs the primary linter before the secondary linter, and gives a rule configured in both places the same severity and options.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `eslint.config.ts`, `oxlint.config.jsonc`, `configs/eslint/flat-configs/eslint-boundaries.flat-config.ts` · Src: [2], [4], project: AGENTS.md

## 5. Error handling

- **[CODE-DOMAIN-ERROR-CLASSES-CONTEXT] Errors are domain classes carrying structured context** — Every thrown application error is a named Error subclass defined in the owning domain error folder and carrying the identifiers the caller needs; bare objects, strings and ad-hoc Error instances are absent where a domain error exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/errors/**` · Src: [1], [3], project: docs/architecture.md §7.4
- **[CODE-EXCEPTIONS-PROPAGATED] Exceptions are never swallowed** — Every catch block and rejected-promise callback re-throws with context, returns a typed failure or maps to a domain error; no catch is empty or silently returns a fallback, and the documented useless-catch rule stays at error.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `src/infrastructure/api/health/**`, `src/app/filters/global-exception/**` · Src: [1], [3], project: AGENTS.md

## 6. Repository script quality

- **[CODE-SCRIPT-COLOCATED-CONSTANTS-TYPES] TypeScript script entries keep constants and types in colocated files** — A TypeScript script entry declares no top-level type, interface, enum or variable statement; script-local constants and types live in the documented colocated files, and code shared by two or more scripts lives in the documented shared area; the documented exemptions apply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/**/*.ts` · Src: project: docs/architecture.md §8.2, project: docs/scripts.md, project: scripts/README.md

## 7. Exports and imports

- **[CODE-TYPE-ONLY-IMPORTS-FINAL-GROUP] Type-only imports close the import groups** — Type-only import paths belong to the final import group, as enforced.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [1], project: AGENTS.md, project: docs/architecture.md §9
- **[CODE-TRAILING-EXPORT-DECLARATIONS] Exports form a trailing block** — Functions and constants are declared before a trailing export block and inline exports are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [1], project: AGENTS.md, project: docs/architecture.md §8.3

## 8. Documentation comments

- **[CODE-DOC-BLOCK-FORM-RULES] Documentation blocks follow the block form** — Each doc-comment block opens with a one-sentence present-tense summary, omits type annotations and forbidden tags, states its failure contract and stays within the documented character limit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**`, `src/contexts/*/application/dto/**`, `src/contexts/*/contracts/dto/**`, `src/**/mappers/**`, `src/contexts/*/domain/repositories/**`, `src/contexts/*/domain/rules/**`, `src/shared/domain/rules/**`, `src/contexts/*/infrastructure/persistence/**`, `src/shared/**/*.ts`, `src/infrastructure/api/**`, `src/app/**`, `packages/schemas/src/**` · Src: [2], project: docs/jsdoc.md §1, project: docs/jsdoc.md §2, project: AGENTS.md

## Sources

[1] typescript-eslint — Rules overview: https://typescript-eslint.io/rules/ (fetched 2026-11-04)
[2] Oxlint — Documentation: https://oxc.rs/docs/guide/usage/linter.html (fetched 2026-11-04)
[3] Refactoring Guru — Code smells: https://refactoring.guru/refactoring/smells (fetched 2026-11-04)
[4] ESLint — Configuration files: https://eslint.org/docs/latest/use/configure/configuration-files (fetched 2026-11-04)
