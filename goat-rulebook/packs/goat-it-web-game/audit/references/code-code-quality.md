# CODE — Code quality & conventions

How the TypeScript and Vue source of the web game is written, linted and kept clean: compiler strictness across every generated Nuxt type context and the Node-run scripts, the escape-hatch policy (`any`, `as`, non-null assertions, `@ts-*`), the health and coverage of the dual ESLint + Oxlint setup and its disable-directive format, dead code, duplication, complexity, naming and magic values, the JSDoc policy, SFC/composable/store coding conventions and consistent error handling.

The professional bar is a codebase whose strictness is enforced by gates that cover the full source surface and cannot be bypassed silently: every type-safety, lint, complexity and duplication limit is a documented decision enforced by a deterministic tool, and every exception is a recorded decision. Platinum aims (section 10) add overall-code duplication and lint-level complexity targets beyond conformance; they never count toward the conformance grade. The other categories have no further reach target here: type strictness, escape hatches, naming and error handling are binary conformance properties.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** file placement, companions, dependency direction, store layering and mutation boundaries, duplicated domain rules, cycles and orphan files → ARCH · framework API misuse (Nuxt, Vue reactivity/SSR, Pinia runtime rules, Zod pitfalls) → STACK · test code conventions → TEST · docs drift → DOCS · unused or undeclared dependencies → SUP · stray `console` calls and server logging → OPS · superseded-result handling → REL · upstream fetch helpers → SEC · CI job wiring → CICD. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. TypeScript strictness](#1-typescript-strictness)
- [2. Lint health](#2-lint-health)
- [3. Dead code](#3-dead-code)
- [4. Duplication](#4-duplication)
- [5. Complexity](#5-complexity)
- [6. Naming & magic values](#6-naming--magic-values)
- [7. JSDoc policy & comments](#7-jsdoc-policy--comments)
- [8. SFC, composable & store conventions](#8-sfc-composable--store-conventions)
- [9. Error-handling consistency](#9-error-handling-consistency)
- [10. Platinum aims](#10-platinum-aims)
- [Sources](#sources)

## 1. TypeScript strictness

- **[CODE-TS-STRICTNESS-EVERY-CONTEXT] TypeScript strictness in every context** — Every generated type context and hand-written tsconfig resolves the documented strict compiler family to enabled, and any deliberate omission is a recorded decision note.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `tsconfig.json`, `scripts/tsconfig.json` · Src: [7], [8]
- **[CODE-SCRIPTS-ERASABLE-SYNTAX] Erasable syntax in Node-run scripts** — Scripts executed directly through Node type stripping use only erasable TypeScript syntax: their tsconfig enforces it and no script uses a construct that needs code generation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/tsconfig.json`, `scripts/**/*.ts` · Src: [7], [8]
- **[CODE-TS7-READINESS] TypeScript 7 readiness** — No tsconfig and no TypeScript block of the Nuxt config sets an option deprecated in TS 6.0 and removed in 7.0 or silences deprecations, and every hand-written tsconfig lists its ambient packages explicitly because the default is an empty list (verified: typescript 6.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tsconfig.json`, `scripts/tsconfig.json`, `nuxt.config.ts` · Src: [8], [9]
- **[CODE-NO-TYPE-ESCAPE-HATCHES] No type escape hatches** — No source file uses `any`, an `as unknown as T` double cast, a non-null assertion or a narrowing `as T` assertion unless it carries the documented disable-directive pair; no `@ts-ignore` or `@ts-nocheck` exists, any `@ts-expect-error` states its reason, and the rules banning these constructs are enforced at error level.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts` · Src: [11], project: AGENTS.md

## 2. Lint health

- **[CODE-LINT-TYPECHECK-GATES-GREEN] Lint and typecheck gates green** — The documented lint command and the documented typecheck command each exit 0 with zero errors, zero warnings and no unknown or missing rule, and the typecheck command is the project type gate wherever the framework build does not type-check.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [10], project: AGENTS.md
- **[CODE-TYPE-AWARE-LINT-TIER] Type-aware lint tier** — Both linters run their TypeScript rules with type information, and every rule of the strict and stylistic type-checked presets, plus the documented extra type-aware rules, is at error level or off only because the other linter enforces it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `oxlint.config.jsonc`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts`, `package.json` · Src: [10], [11]
- **[CODE-OXLINT-RULE-INVENTORY-COMPLETE] Oxlint rule inventory complete** — The documented rule-inventory command exits 0: every rule exposed by the installed Oxlint, outside the documented excluded plugins, is configured explicitly, on or off.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: project: scripts/check-oxlint-rules.ts
- **[CODE-NO-CROSS-LINTER-DRIFT] No cross-linter drift** — The two linters are wired so that Oxlint's configuration is the last ESLint override, Oxlint runs before ESLint, and a rule configured in both has identical severity and options, with thresholds sourced from one shared constants module and the line-length limit equal to the editor configuration (verified: eslint-plugin-oxlint 1.89).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/**`, `oxlint.config.jsonc` · Src: [10], [12]
- **[CODE-DISABLE-DIRECTIVE-POLICY] Disable-directive policy** — Every lint-disable directive in production code is a next-line directive naming specific rules and preceded by the documented two-line reason format, with no file-level, block-level or rule-less directive unless a decision note approves it, and the directive density never exceeds the previous audit's recorded value.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts`, `scripts/**/*.ts` · Src: project: AGENTS.md
- **[CODE-LINT-SCOPE-COMPLETE] Lint scope complete** — Both linters ignore only generated, vendored or tool-output paths; no source, scripts, configuration or test directory is ignored by either linter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/eslint.constants.ts`, `oxlint.config.jsonc` · Src: [10]

## 3. Dead code

- **[CODE-NO-DEAD-CODE-OR-LINT-CONFIG] No dead code or dead lint configuration** — The documented dead-code scan reports zero unused files, exports, exported types, enum members and duplicate exports (framework-discovered entries justified in the report), and every lint configuration file, shared lint constant and Oxlint override glob is used or matches at least one tracked file.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [18]
- **[CODE-NO-COMMENTED-OUT-OR-UNREACHABLE] No commented-out or unreachable code** — Source contains no commented-out code, no disabled statement kept just in case, no constant-false branch, no dead branch after an exhaustive narrowing and no statement after `return` or `throw`; no tsconfig permits unreachable code, and the rules detecting unreachable, constant-condition and unnecessary-condition code are enforced at error level.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts` · Src: [1]
- **[CODE-NO-UNUSED-COMPONENT-CSS] No unused component CSS** — Every selector in a component style block matches a class, attribute or element of that component's template, and every global class is referenced.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**/*.vue`, `app/assets/css/**` · Src: [13]

## 4. Duplication

- **[CODE-DUPLICATION-GATES-ENFORCED] Duplication gates enforced** — The documented duplication gates pass: the quality-gate duplicated-lines density on new code is within the documented ceiling with only documented exclusions, the clone detector reports no new clone against the PR base, and no two components exceed the documented similarity ceiling.
  Evidence: `command` · Diff: ✗ · Severity: medium · Look: `sonar-project.properties` · Src: [2], [5], [19], [20]
- **[CODE-NO-DUPLICATED-LITERALS] No duplicated literals or config** — Every literal array, object, regular expression or default value used in two or more production files is defined once in a constants or enums module and imported, and the rule enforcing this is at error level, covers all production source and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `server/**/*.ts`, `shared/constants/**` · Src: [1]
- **[CODE-ONE-IMPLEMENTATION-PER-CONCERN] One implementation per concern** — Each concern covered by a documented shared helper (async lanes, toasts, time/string/object/locale helpers, collection and equality utilities) has exactly one implementation, and no change re-implements it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/core/useAsyncAction/**`, `app/composables/ui/useAppToast/**`, `shared/utils/helpers/**` · Src: [1], project: docs/architecture.md §4.2

## 5. Complexity

- **[CODE-COMPLEXITY-BUDGETS-ENFORCED] Complexity budgets enforced** — The quality gate reports no open cognitive-complexity issue on source, and the cyclomatic complexity rule is configured with an explicit documented maximum in both linters.
  Evidence: `command` · Diff: ✗ · Severity: medium · Look: `sonar-project.properties` · Src: [3], [4], [6]
- **[CODE-FUNCTION-SIZE-PARAMETER-CAPS] Function size and parameter caps** — The function-length rule is at error level with the documented maximum in both linters for production code, overrides are limited to spec, setup and store files, and no production function exceeds the documented positional-parameter budget, related parameters beyond it forming a typed options object.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `configs/eslint/eslint.constants.ts`, `configs/eslint/flat-configs/**`, `oxlint.config.jsonc` · Src: [1], project: configs/eslint/eslint.constants.ts
- **[CODE-BOUNDED-NESTING] Bounded nesting** — No function body and no template nests control structures beyond the documented depth limits, and the depth rule is enabled in both linters.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/**/*.ts`, `server/**/*.ts`, `shared/**/*.ts` · Src: [1], [4]
- **[CODE-TYPED-LOOKUP-MAPS-DISCRIMINANTS] Typed lookup maps for discriminants** — A mapping over a union uses an exhaustively typed lookup object that fails to compile when a member is added, and no conditional chain exceeds the documented branch limit on one discriminant while switch statements stay restricted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/utils/**`, `shared/utils/**`, `configs/eslint/flat-configs/eslint-global.flat-config.ts` · Src: [1], [11], project: configs/eslint/flat-configs/eslint-global.flat-config.ts

## 6. Naming & magic values

- **[CODE-NO-MAGIC-VALUES] No magic numbers or inline domain literals** — The magic-number rule is at error level in both linters with only the documented ignore list and disabled only for spec, fixture, constants and config overrides; numeric limits, durations and sizes live in constants modules with unit-suffixed names; and cookie names, store ids, route paths, locale codes, error codes, log event names and API paths come from constants, enums or shared schema constant arrays.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `oxlint.config.jsonc`, `configs/eslint/flat-configs/eslint-global.flat-config.ts`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts` · Src: [11]
- **[CODE-NAMING-ENFORCED-SELF-EXPLANATORY] Naming enforced and self-explanatory** — The naming-convention rule is at error level with the shared documented configuration and no per-file override relaxes it for production code; project symbol forms follow the documented naming conventions; and exported names state their domain meaning without abbreviations beyond the documented exceptions or generic placeholders.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/eslint.constants.ts`, `configs/eslint/flat-configs/**` · Src: [11], project: configs/eslint/eslint.constants.ts

## 7. JSDoc policy & comments

- **[CODE-COMMENT-MARKER-POLICY] Comment and marker policy** — Source files contain no plain comment other than documented JSDoc surfaces, the lint-disable pair and `@example` inline comments, and contain no `TODO`, `FIXME`, `XXX` or `HACK` marker because open work is tracked as a GitHub issue.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts`, `scripts/**/*.ts` · Src: [21], project: docs/jsdoc.md §4
- **[CODE-JSDOC-PUBLIC-API-SEMANTICS] JSDoc on public APIs adding semantics** — Every surface in the documented JSDoc table has its required block in the documented style, and each block documents what TypeScript cannot express (side effects, lifecycle, invariants, failure behaviour, units, fallbacks) rather than restating the symbol name or types.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**`, `app/stores/**`, `app/repositories/**`, `server/utils/**`, `shared/utils/**`, `shared/types/**` · Src: [21], project: docs/jsdoc.md §1

## 8. SFC, composable & store conventions

- **[CODE-SFC-STRUCTURE-IDENTITY] SFC structure and component identity** — Every `.vue` file follows the documented structure: the documented script form and block order, a multi-word component name matching its filename (documented exceptions only), and scoped component styles with global styles confined to the documented locations.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `configs/eslint/flat-configs/eslint-vue.flat-config.ts` · Src: project: docs/architecture.md §4.1, project: AGENTS.md
- **[CODE-TYPED-COMPONENT-CONTRACT] Typed component contract and simple templates** — Props, emits, slots and exposed members are declared through type-based macros from the component contract types, every emitted event is declared, and templates contain no chained calls, multi-step expressions or inline business logic, each `computed` performing one derivation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue`, `app/components/**/*.types.ts` · Src: [13], [14], [15], project: docs/architecture.md §4.1
- **[CODE-STABLE-V-FOR-KEYS] Stable list keys and no conditional with list** — Every list render binds its key to a stable domain identity (never an index, an index-derived composite or a random value), and a conditional directive and a list directive never sit on the same element; the rules enforcing both are at error level, cover every Vue source file and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue` · Src: [13]
- **[CODE-COMPOSABLE-RETURN-CONTRACT] Composable return contract** — Every composable is a named `use*` function whose explicit return annotation references a named type from its colocated types file, and it returns a plain object of refs, computed refs and functions, never a reactive object.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/**/use*.ts`, `app/composables/**/use-*.types.ts` · Src: [16], project: docs/architecture.md §4.2
- **[CODE-STORE-DEFINITION-SHAPE] Store definition shape** — Each store file declares exactly one setup store using the documented store-id enum, with no option-syntax store, no string-literal id and no second store definition in the file.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/stores/**/*.store.ts`, `app/stores/store.enums.ts` · Src: [17], project: AGENTS.md
- **[CODE-EXPLICIT-IMPORTS-NO-BARRELS] Explicit imports, aliases, no barrels, named exports** — Imports use the documented project aliases and never relative paths, project utilities are imported explicitly even where the framework auto-imports them, no file re-exports another module or only aliases a symbol, and default exports appear only where a framework entrypoint or config file requires them; the rules enforcing this are at error level, cover all production source and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts` · Src: project: docs/architecture.md §7, project: AGENTS.md

## 9. Error-handling consistency

- **[CODE-NO-SILENT-CATCH-NARROWED] No silent catch, caught values narrowed** — Every `catch` block and `.catch()` callback re-throws with context, returns a typed failure, or records the error and surfaces a localized message, and every caught value is typed `unknown` and narrowed before property access, the unknown-catch-variable rule being enforced at error level.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts` · Src: [1], project: AGENTS.md
- **[CODE-ONE-FAILURE-CONTRACT-PER-MODULE] One failure contract per module** — Each repository, store action, server helper and handler either always throws or always returns the documented typed result, and no module mixes error swallowing with typed failures.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/repositories/**`, `app/stores/**`, `server/utils/**`, `server/api/**`, `shared/types/async-result.types.ts` · Src: [1], project: docs/architecture.md §4.3
- **[CODE-VALIDATION-ERRORS-PROPAGATE] Validation errors propagate** — No error handler wraps schema parsing unless the caller can recover, and every non-throwing parse result is branched on success before its data is read; the rules enforcing this are at error level, cover all production source and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/repositories/**`, `server/**/*.ts`, `shared/schemas/**` · Src: project: AGENTS.md
- **[CODE-NO-FLOATING-PROMISES] No floating promises** — Every promise is awaited, returned or explicitly discarded with `void`, and the floating-promise and misused-promise rules are enforced at error level.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts` · Src: [11]

## 10. Platinum aims

- **[CODE-OVERALL-DUPLICATION-WITHIN-CEILING] Overall-code duplication within the quality-gate ceiling** — The quality-gate duplicated-lines density on overall code, not only new code, stays within the documented ceiling.
  Evidence: `command` · Diff: ✗ · Target: reach · Severity: low · Look: `sonar-project.properties` · Src: [2], [5]
- **[CODE-LINT-LEVEL-COGNITIVE-COMPLEXITY] Cognitive complexity enforced at lint level** — A cognitive-complexity lint rule runs in the lint gate with a threshold not above the documented budget, so a violation fails locally before the quality-gate analysis.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `configs/eslint/**`, `oxlint.config.jsonc` · Src: [3], [4]

## Sources

[1] Refactoring Guru — Code Smells catalog — https://refactoring.guru/refactoring/smells — fetched 2026-10-31 (catalog 2014–2026)
[2] SonarQube Cloud — Understanding measures and metrics — https://docs.sonarsource.com/sonarqube-cloud/managing-your-projects/metric-definitions/ — fetched 2026-10-31 (current 2026)
[3] SonarSource SonarJS — rule S3776 metadata (JSON) — https://raw.githubusercontent.com/SonarSource/SonarJS/master/sonar-plugin/javascript-checks/src/main/resources/org/sonar/l10n/javascript/rules/javascript/S3776.json — fetched 2026-10-31 (master 2026)
[4] SonarSource eslint-plugin-sonarjs — cognitive-complexity rule source — https://raw.githubusercontent.com/SonarSource/eslint-plugin-sonarjs/master/src/rules/cognitive-complexity.ts — fetched 2026-10-31 (master 2026)
[5] SonarQube Cloud — Understanding quality gates — https://docs.sonarsource.com/sonarqube-cloud/standards/managing-quality-gates/introduction-to-quality-gates.md — fetched 2026-10-31 (current 2026)
[6] Sonar — Cognitive Complexity white paper — https://www.sonarsource.com/resources/cognitive-complexity/ — fetched 2026-10-31 (2021-04-05)
[7] TypeScript — TSConfig Reference — https://www.typescriptlang.org/tsconfig/ — fetched 2026-10-31 (current 2026; typescript 6.0 installed)
[8] TypeScript blog — Announcing TypeScript 6.0 — https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ — fetched 2026-10-31 (2026-03-23; typescript 6.0 installed)
[9] TypeScript blog index — https://devblogs.microsoft.com/typescript/ — fetched 2026-10-31 (TS 7.0 2026-07-08, TS 7.1 beta 2026-10-20)
[10] typescript-eslint — Shared Configs — https://typescript-eslint.io/users/configs/ — fetched 2026-10-31 (docs v8.72; library 8.66 installed)
[11] typescript-eslint — Rules overview — https://typescript-eslint.io/rules/ — fetched 2026-10-31 (docs v8.72; library 8.66 installed)
[12] eslint-plugin-oxlint — README — https://github.com/oxc-project/eslint-plugin-oxlint — fetched 2026-10-31 (library 1.89)
[13] Vue.js Style Guide — Priority A: Essential — https://vuejs.org/style-guide/rules-essential — fetched 2026-10-31 (current 2026; vue 3.5)
[14] Vue.js Style Guide — Priority B: Strongly Recommended — https://vuejs.org/style-guide/rules-strongly-recommended — fetched 2026-10-31 (current 2026; vue 3.5)
[15] Vue.js Style Guide — Priority D: Use with Caution — https://vuejs.org/style-guide/rules-use-with-caution — fetched 2026-10-31 (current 2026; vue 3.5)
[16] Vue.js — Composables — https://vuejs.org/guide/reusability/composables.html — fetched 2026-10-31 (current 2026; vue 3.5)
[17] Pinia — Defining a Store — https://pinia.vuejs.org/core-concepts/ — fetched 2026-10-31 (docs v3.x; pinia 4.1 installed)
[18] Knip — Issue Types — https://knip.dev/reference/issue-types — fetched 2026-10-31 (knip v6)
[19] jscpd — README — https://github.com/kucherenko/jscpd — fetched 2026-10-31 (jscpd v5)
[20] jscpd — The config file — https://jscpd.dev/reference/config-file — fetched 2026-10-31 (jscpd v5)
[21] Google eng-practices — What to look for in a code review — https://google.github.io/eng-practices/review/reviewer/looking-for.html — fetched 2026-10-31 (current 2026)
