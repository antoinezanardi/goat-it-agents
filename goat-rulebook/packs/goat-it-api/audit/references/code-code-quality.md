# CODE — Code quality & conventions

Code-quality conformance of the repository's source: compiler strictness, type-safety conventions, function and class conventions, naming, exports and imports, constants and magic values, dead-code hygiene, lint governance, error handling, documentation comments and repository-script quality. The bar is the documented conventions: a violation is a finding even when the code works, while deterministic lint enforcement verifies coverage in the same change rather than being restated as a duplicate checklist rule.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** file placement, companions, dependency direction, module wiring and duplicated domain rules → ARCH · framework API misuse (NestJS DI runtime, Fastify, Mongoose, Zod/nestjs-zod, SWC build) → STACK · test strategy, assertions, coverage and mutation → TEST · docs drift → DOCS · unused or undeclared dependencies → SUP · log content and PII → PRIV/OPS · timeout and retry semantics → REL · CI job wiring → CICD · agent and skill files → AGENT

## Contents

- [1. Type safety](#1-type-safety)
- [2. Function and class conventions](#2-function-and-class-conventions)
- [3. Naming](#3-naming)
- [4. Exports and imports](#4-exports-and-imports)
- [5. Constants and magic numbers](#5-constants-and-magic-numbers)
- [6. Dead code and hygiene](#6-dead-code-and-hygiene)
- [7. Lint governance](#7-lint-governance)
- [8. Error handling](#8-error-handling)
- [9. Documentation comments](#9-documentation-comments)
- [10. Repository script quality](#10-repository-script-quality)
- [Sources](#sources)

## 1. Type safety

- **[CODE-STRICT-COMPILER-ENABLED] The strict compiler family stays on across every project** — Every configured compiler project enables the documented strict compiler family and disables none of its strict flags.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/typescript/tsconfig.app.json`, `configs/typescript/tsconfig.spec.json`, `configs/typescript/tsconfig.acceptance.json`, `configs/typescript/tsconfig.eslint.json` · Src: [1], [2], project: AGENTS.md
- **[CODE-EXPLICIT-ANY-ABSENT] Explicit any usage is absent from production and test source** — No annotation, assertion, array type, generic argument or default type uses explicit any; the documented type-safety rules stay at error and untrusted values start as unknown.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `tests/**/*.ts`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts`, `oxlint.config.jsonc` · Src: [3], project: AGENTS.md
- **[CODE-NON-NULL-ASSERTIONS-ABSENT] Non-null assertions are not used to silence the compiler** — Production expressions contain no non-null assertion or double cast to silence the compiler; only the documented ODM definite-assignment and test-double bridging exceptions apply.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [3], project: AGENTS.md
- **[CODE-CLOSED-SETS-CONSTANT-LITERALS] Closed sets are constant literals or objects, not enums** — Every closed set is an exported constant literal or object, and every closed value list is an exported upper-case constant array; no enum declaration exists in source and the documented enum-ban rules stay at error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], [4], project: AGENTS.md
- **[CODE-TYPE-ESCAPE-HATCHES-JUSTIFIED] Type escape hatches are absent or justified** — Source contains no type-ignore or type-check-skip directive; any expected-error directive states its reason, the documented suppression rule stays at error, and no temporary cast exists without the documented two-line disable pair.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [3], project: AGENTS.md
- **[CODE-UNTRUSTED-VALUES-UNKNOWN-NARROWED] Untrusted values are unknown until narrowed** — Untrusted values enter as unknown and are narrowed by a runtime check, schema parse or type guard before use; no catch clause annotates its variable with a concrete type.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `src/infrastructure/api/config/**`, `src/app/filters/global-exception/**` · Src: [3], project: AGENTS.md
- **[CODE-TYPE-ALIASES-PREFERRED] Type aliases are preferred and primitives are not wrapped** — Object shapes use type aliases rather than interfaces; no alias wraps a primitive; and type-only imports are used only for symbols never read at runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [3], project: AGENTS.md

## 2. Function and class conventions

- **[CODE-FUNCTION-RETURN-TYPES-DECLARED] Every function declares its return type** — Every function, method, mapper, helper and guard declares an explicit return type; only the documented test-callback exemption applies.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], project: AGENTS.md
- **[CODE-CLASS-MEMBER-ACCESSIBILITY-DECLARED] Every class member declares accessibility** — Every field, method, accessor and static member declares explicit accessibility; no class relies on implicit public visibility, and the documented member-accessibility rule stays at error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], project: AGENTS.md
- **[CODE-INJECTED-DEPENDENCIES-READONLY-PARAMETERS] Injected dependencies are readonly constructor parameters** — Every injected dependency is declared as a private readonly constructor parameter and never assigned in the constructor body; parameter properties allow only that documented form.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], project: AGENTS.md
- **[CODE-FUNCTION-LENGTH-LIMITED] Functions stay within the documented length limit** — Every function stays within the documented line limit, with only the documented line-count and override exceptions; the limit rule stays at error in both linters.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/eslint.constants.ts`, `oxlint.config.jsonc`, `src/**/*.ts` · Src: [4], [5], project: AGENTS.md
- **[CODE-LINE-LENGTH-LIMITED] Lines stay within the documented character limit** — Every line stays within the documented character limit, with only the documented exceptions; the limit rule remains enforced by the style configuration.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `configs/eslint/eslint.constants.ts`, `configs/eslint/flat-configs/eslint-stylistic.flat-config.ts` · Src: [5], project: AGENTS.md
- **[CODE-SWITCH-STATEMENTS-ABSENT] Switch statements are not used** — No switch statement or case clause exists; every union is handled through a documented alternative, and the exhaustiveness rule stays available for legacy switches under review.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/flat-configs/eslint-global.flat-config.ts`, `src/**/*.ts` · Src: [5], [6], project: AGENTS.md
- **[CODE-TERNARIES-PURE-VALUE] Ternaries assign values only** — Every conditional expression produces a value and is never used for a side effect or statement; nested and multi-line ternaries are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [5], [6], project: AGENTS.md

## 3. Naming

- **[CODE-BOOLEAN-NAMES-ALLOWED-PREFIX] Boolean names carry an allowed prefix** — Every boolean variable, property and parameter starts with one of the documented allowed prefixes and none of the documented prohibited names is used without a prefix.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `configs/eslint/eslint.constants.ts` · Src: [3], project: AGENTS.md
- **[CODE-CRUD-VERB-VOCABULARY] CRUD operations use the documented verb vocabulary** — Every operation name uses the documented CRUD verb vocabulary; prohibited update and hard-delete verbs are absent from use cases, commands, repository methods and route handlers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**`, `src/contexts/*/domain/repositories/**` · Src: project: AGENTS.md, project: docs/architecture.md §8.1
- **[CODE-CASING-ARTIFACT-TYPE] Casing follows the artifact type** — Files, directories, classes, types, members and exported constants use the documented casing for their artifact kind; the documented casing rules stay at error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `configs/eslint/eslint.constants.ts` · Src: [3], [4], project: AGENTS.md
- **[CODE-CONSTANT-CASING-UNIT-SUFFIX] Constants use the documented casing and carry their unit** — Every numeric limit, duration or size constant uses the documented upper-case naming with a unit suffix and lives in a constants file; bare time or size names are absent.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.constants.ts` · Src: project: AGENTS.md, project: docs/architecture.md §4.1
- **[CODE-DOMAIN-MEANING-NAMES] Names state domain meaning** — Repository methods, mappers and policies use the documented project vocabulary; abbreviations and placeholders never replace a domain name, and each file holds one primary class.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/**`, `src/contexts/*/domain/**` · Src: [6], project: AGENTS.md, project: docs/architecture.md §4.1
- **[CODE-ARTIFACT-SUFFIX-ROLE] Artifact suffixes match their role** — Every artifact name uses the documented suffix for its role, and the documented spec filename rule stays enabled.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts` · Src: [4], project: AGENTS.md, project: docs/architecture.md §8.1

## 4. Exports and imports

- **[CODE-TRAILING-EXPORT-BLOCK] Exports follow the documented trailing export block convention** — Functions and constants are declared before a trailing export block and inline exports are absent; classes follow the documented export convention for primary and wrapped declarations.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], project: AGENTS.md, project: docs/architecture.md §8.3
- **[CODE-NAMED-EXPORT-MODULES] No default exports, barrels or type re-exports** — Production modules use named exports only; no default export, barrel file, re-export-only file or type re-export exists except the documented package-entrypoint and tooling-required exceptions; types are imported from their canonical source.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `src/**/*.ts`, `packages/schemas/src/**`, `configs/**/*.ts` · Src: [3], project: AGENTS.md, project: docs/architecture.md §8.3
- **[CODE-IMPORT-GROUP-ORDER] Imports use the documented group order** — Imports are separated into the documented groups in the documented order; no file interleaves groups or sorts alphabetically across them, and type-only import paths belong to the final group as enforced.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [3], project: AGENTS.md, project: docs/architecture.md §9
- **[CODE-ALIASED-DUPLICATE-FREE-IMPORTS] Imports are alias-based, duplicate-free and namespace-free** — Files in source and tests use registered aliases with no relative specifiers; duplicate and self-import rules stay at error; namespace imports are absent from production code and appear in tests only where spying on a module export requires them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [3], [4], project: AGENTS.md, project: docs/architecture.md §9
- **[CODE-CLASS-FILE-SINGLE-CLASS] One class per file, no loose class-file artifacts** — A class file contains only its class and imports; module-level constants, types and helpers live in the documented nearest kind folder, and the one-class-per-file rule stays at error with the documented grouped-error exception.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `oxlint.config.jsonc` · Src: [3], project: AGENTS.md, project: docs/architecture.md §4.2
- **[CODE-SIDE-EFFECT-IMPORTS-BOOTSTRAP] Side-effect imports are limited to bootstrap prerequisites** — Only the documented bootstrap side-effect imports are allowed; production modules otherwise import only symbols they use.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `configs/eslint/flat-configs/eslint-import.flat-config.ts` · Src: [3], project: docs/architecture.md §6.1

## 5. Constants and magic numbers

- **[CODE-MAGIC-NUMBERS-ABSENT] Magic numbers are absent outside the documented exceptions** — No numeric literal outside the documented ignored set appears in production code; numeric limits, ports, retry counts and sizes come from named constants, with only the documented overrides.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `configs/eslint/eslint.constants.ts`, `oxlint.config.jsonc`, `configs/eslint/flat-configs/eslint-global.flat-config.ts` · Src: [4], [5], project: AGENTS.md
- **[CODE-LIMIT-DURATION-CONSTANTS] Limits and durations live in the nearest constants file** — Every numeric limit, duration, retry count or buffer size is declared once in the nearest documented constants file and imported by consumers rather than duplicated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.constants.ts` · Src: project: AGENTS.md, project: docs/architecture.md §4.1
- **[CODE-DOMAIN-STRINGS-DECLARED-ONCE] Domain strings are declared once** — Every shared domain string comes from a constants file, a published persistence contract or the shared schemas package; no production file repeats a domain string another module owns.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/domain/constants/**`, `src/contexts/*/contracts/persistence/**`, `src/shared/domain/constants/**` · Src: [6], project: docs/architecture.md §5.4, project: docs/architecture.md §8.1
- **[CODE-DUPLICATED-LITERALS-EXTRACTED] Duplicated literals and configuration are extracted** — An identical literal array, object, regular expression or default repeated across production files is defined once in a constants file or pure helper and imported; duplicated configuration blocks are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `scripts/**/*.ts` · Src: [6], project: AGENTS.md

## 6. Dead code and hygiene

- **[CODE-UNFINISHED-WORK-MARKERS-ABSENT] No unfinished-work markers remain** — Source contains no documented unfinished-work marker; open work is tracked as an issue.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts`, `scripts/**` · Src: [7], project: AGENTS.md
- **[CODE-COMMENTED-UNREACHABLE-CODE-ABSENT] No commented-out or unreachable code** — Source contains no commented-out statements, constant-false branches, dead branches after exhaustive narrowing or statements after a return or throw; the documented unreachable-code rules stay at error.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [3], [7], project: AGENTS.md
- **[CODE-PRODUCTION-APPLICATION-LOGGER] Production code logs through the application logger** — Production code logs only through the documented application logger; console calls are absent outside the documented overrides.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `oxlint.config.jsonc` · Src: [4], project: AGENTS.md
- **[CODE-UNUSED-CODE-CONFIG-ABSENT] No unused files, exports or lint configuration** — Every production module is reachable from the application entrypoint, every flat lint config is imported by the lint entry config, every exported lint constant is consumed by a configuration, and every lint override glob matches at least one tracked file.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [5], project: AGENTS.md
- **[CODE-EMPTY-PLACEHOLDER-FILES-ABSENT] No empty or placeholder files** — No empty file, empty export block, uncalled stub function or placeholder module exists in source, tests or the shared schemas package; the documented empty-file rule stays at error.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts`, `packages/schemas/src/**` · Src: [4], project: AGENTS.md

## 7. Lint governance

- **[CODE-LINT-TYPECHECK-GATES-GREEN] Lint and typecheck gates are green** — The documented lint command exits successfully with zero errors and zero warnings, and the documented typecheck command exits successfully with zero diagnostics; neither linter reports an unknown, missing or crashing rule.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3], [4], project: AGENTS.md
- **[CODE-DISABLE-DIRECTIVE-RULE-FORMAT] Disable directives use the documented rule-specific format** — Every lint-disable directive names specific rules and is immediately preceded by the documented justification comment; production code has no file-level or block-level directive and no rule-less disable unless a recorded decision approves the instance.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [4], project: AGENTS.md
- **[CODE-DISABLE-DIRECTIVE-NAMESPACE-FORM] Disable directives use the documented rule namespace form** — Every lint-disable comment names rules with the documented namespaced form and never uses a prefix incompatible with the primary linter, so the directive applies identically in both lint engines.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.ts`, `tests/**/*.ts` · Src: [4], project: AGENTS.md
- **[CODE-LINT-RULE-INVENTORY-COMPLETE] The lint rule inventory is complete** — The documented rule-inventory check exits successfully: every rule exposed by the installed primary linter, minus the documented exclusions, is explicitly enabled or disabled in the lint config, and the corresponding secondary-linter inventory check passes.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [4], project: scripts/checks/lint/check-oxlint-rules/check-oxlint-rules.ts
- **[CODE-LINTERS-STAY-ALIGNED] The two linters do not drift** — The lint entry configuration bridges the primary linter config after the project configs, composes package-boundary blocks after that bridge, runs the primary linter before the secondary linter, and gives a rule configured in both places the same severity and options.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `eslint.config.ts`, `oxlint.config.jsonc`, `configs/eslint/flat-configs/eslint-boundaries.flat-config.ts` · Src: [4], [5], project: AGENTS.md

## 8. Error handling

- **[CODE-EXCEPTIONS-PROPAGATED] No exception is swallowed** — Every catch block and rejected-promise callback re-throws with context, returns a typed failure or maps to a domain error; no catch is empty or silently returns a fallback, and the documented useless-catch rule stays at error.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `src/infrastructure/api/health/**`, `src/app/filters/global-exception/**` · Src: [3], [6], project: AGENTS.md
- **[CODE-CAUGHT-VALUES-NARROWED] Caught values are narrowed before use** — A catch variable is typed unknown and narrowed with an Error check, instanceof or type guard before reading message, name, stack or a custom field; the documented catch-variable rule stays at error.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.ts` · Src: [3], project: AGENTS.md
- **[CODE-DOMAIN-ERROR-CLASSES-CONTEXT] Errors are domain classes carrying structured context** — Every thrown application error is a named Error subclass defined in the owning domain error folder and carrying the identifiers the caller needs; bare objects, strings and ad-hoc Error instances are absent where a domain error exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/errors/**` · Src: [3], [6], project: docs/architecture.md §7.4
- **[CODE-ERROR-INSTANCES-EXCLUSIVELY-THROWN] Only Error instances are thrown** — Only Error instances are thrown or passed to promise rejection; no string, object or other bare value is thrown.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [3], project: docs/architecture.md §7.4
- **[CODE-FLOATING-PROMISES-ABSENT] Promises are never left floating** — Every promise is awaited, returned or explicitly marked void; the documented floating-promise and misused-promise rules stay at error, catch-or-return and always-return remain on, and no async function lacks an await.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.ts`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts`, `oxlint.config.jsonc` · Src: [3], project: AGENTS.md

## 9. Documentation comments

- **[CODE-PUBLIC-TSDOC-BLOCKS] Public logic surfaces carry the documented TSDoc blocks** — Every public logic surface in the documented TSDoc scope carries the required block, and no block is added to a surface excluded by that scope; each block opens with a one-sentence present-tense summary, documents semantics the signature cannot express, omits type annotations and forbidden tags, states its failure contract, and stays within the documented character limit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**`, `src/contexts/*/application/dto/**`, `src/contexts/*/contracts/dto/**`, `src/**/mappers/**`, `src/contexts/*/domain/repositories/**`, `src/contexts/*/domain/rules/**`, `src/shared/domain/rules/**`, `src/contexts/*/infrastructure/persistence/**`, `src/shared/**/*.ts`, `src/infrastructure/api/**`, `src/app/**`, `packages/schemas/src/**` · Src: [4], project: docs/jsdoc.md §1, project: docs/jsdoc.md §2, project: AGENTS.md

## 10. Repository script quality

- **[CODE-SCRIPT-DESCRIPTION-HEADER] Every script entry carries a description header** — Every script entry opens with the documented description header and documents its interface as required by the scripts guide; the documented exemptions apply.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `scripts/**/*.sh`, `scripts/**/*.ts` · Src: project: docs/scripts.md, project: scripts/README.md, project: AGENTS.md
- **[CODE-SCRIPT-COLOCATED-CONSTANTS-TYPES] TypeScript script entries keep constants and types in colocated files** — A TypeScript script entry declares no top-level type, interface, enum or variable statement; script-local constants and types live in the documented colocated files, and code shared by two or more scripts lives in the documented shared area; the documented exemptions apply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/**/*.ts` · Src: project: docs/architecture.md §8.2, project: docs/scripts.md, project: scripts/README.md

## Sources

[1] TypeScript — TSConfig reference: https://www.typescriptlang.org/tsconfig/ (fetched 2026-11-04)
[2] TypeScript blog — Announcing TypeScript 6.0: https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ (fetched 2026-11-04)
[3] typescript-eslint — Rules overview: https://typescript-eslint.io/rules/ (fetched 2026-11-04)
[4] Oxlint — Documentation: https://oxc.rs/docs/guide/usage/linter.html (fetched 2026-11-04)
[5] ESLint — Configuration files: https://eslint.org/docs/latest/use/configure/configuration-files (fetched 2026-11-04)
[6] Refactoring Guru — Code smells: https://refactoring.guru/refactoring/smells (fetched 2026-11-04)
[7] Google engineering practices — What to look for in a code review: https://google.github.io/eng-practices/review/reviewer/looking-for.html (fetched 2026-11-04)
