# CODE — Code quality & conventions

How the TypeScript and Vue source of the web game is written, linted and kept clean: compiler strictness across every generated Nuxt type context and the Node-run scripts, the escape-hatch policy (`any`, `as`, non-null assertions, `@ts-*`), the health and coverage of the dual ESLint + Oxlint setup and its disable-directive format, dead code, duplication, complexity, naming and magic values, the JSDoc policy, SFC/composable/store coding conventions and consistent error handling.

The professional bar is a codebase whose strictness is enforced by gates that cover the full source surface and cannot be bypassed silently: every type-safety, lint, complexity and duplication limit is a documented decision enforced by a deterministic tool, and every exception is a recorded decision.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** file placement, companions, dependency direction, store layering and mutation boundaries, duplicated domain rules, cycles and orphan files → ARCH · framework API misuse (Nuxt, Vue reactivity/SSR, Pinia runtime rules, Zod pitfalls) → STACK · test code conventions → TEST · docs drift → DOCS · unused or undeclared dependencies → SUP · stray `console` calls and server logging → OPS · superseded-result handling → REL · upstream fetch helpers → SEC · CI job wiring → CICD. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Type safety](#1-type-safety)
- [2. Duplication](#2-duplication)
- [3. Complexity](#3-complexity)
- [4. SFC and composable conventions](#4-sfc-and-composable-conventions)
- [5. Function and class conventions](#5-function-and-class-conventions)
- [6. Constants and literals](#6-constants-and-literals)
- [7. Dead code and hygiene](#7-dead-code-and-hygiene)
- [8. Lint governance](#8-lint-governance)
- [9. Error handling](#9-error-handling)
- [Sources](#sources)

## 1. Type safety

- **[CODE-SCRIPTS-ERASABLE-SYNTAX] Erasable syntax in Node-run scripts** — Scripts executed directly through Node type stripping use only erasable TypeScript syntax: their tsconfig enforces it and no script uses a construct that needs code generation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/tsconfig.json`, `scripts/**/*.ts` · Src: [6], [7]

## 2. Duplication

- **[CODE-DUPLICATION-GATES-ENFORCED] Duplication gates enforced** — The documented duplication gates pass: the quality-gate duplicated-lines density on new code is within the documented ceiling with only documented exclusions, the clone detector reports no new clone against the PR base, and no two components exceed the documented similarity ceiling.
  Evidence: `command` · Diff: ✗ · Severity: medium · Look: `sonar-project.properties` · Src: [1], [4], [8], [9]
- **[CODE-OVERALL-DUPLICATION-WITHIN-CEILING] Overall-code duplication within the quality-gate ceiling** — The quality-gate duplicated-lines density on overall code, not only new code, stays within the documented ceiling.
  Evidence: `command` · Diff: ✗ · Severity: low · Look: `sonar-project.properties` · Src: [1], [4]

## 3. Complexity

- **[CODE-COMPLEXITY-BUDGETS-ENFORCED] Complexity budgets enforced** — The quality gate reports no open cognitive-complexity issue on source, and the cyclomatic complexity rule is configured with an explicit documented maximum in both linters.
  Evidence: `command` · Diff: ✗ · Severity: medium · Look: `sonar-project.properties` · Src: [2], [3], [5]

## 4. SFC and composable conventions

- **[CODE-AUTO-IMPORTED-UTILITIES-EXPLICIT] Project utilities are imported explicitly** — Project utilities are imported explicitly even where the framework auto-imports them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts` · Src: project: docs/architecture.md §7, project: AGENTS.md

## 5. Function and class conventions

- **[CODE-FUNCTION-LENGTH-OVERRIDE-SCOPE] Function-length overrides are limited** — Function-length rule overrides are limited to spec, setup and store files.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `configs/eslint/eslint.constants.ts`, `configs/eslint/flat-configs/**`, `oxlint.config.jsonc` · Src: [12], project: configs/eslint/eslint.constants.ts

## 6. Constants and literals

- **[CODE-MAGIC-RULE-OVERRIDE-SCOPE] Magic-number overrides are limited** — The magic-number rule has only the documented ignore list and is disabled only for spec, fixture, constants and config overrides.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `oxlint.config.jsonc`, `configs/eslint/flat-configs/eslint-global.flat-config.ts`, `configs/eslint/flat-configs/eslint-typescript.flat-config.ts` · Src: [13]

## 7. Dead code and hygiene

- **[CODE-COMMENT-FORMS-LIMITED] Only documented comment forms appear** — Source files contain no plain comment other than documented JSDoc surfaces, the lint-disable pair and `@example` inline comments.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts`, `scripts/**/*.ts` · Src: [14], project: docs/jsdoc.md §4

## 8. Lint governance

- **[CODE-LINTER-BRIDGE-ORDER] The linter bridge order is fixed** — The two linters are wired so that Oxlint's configuration is the last ESLint override, Oxlint runs before ESLint, and a rule configured in both has identical severity and options, with thresholds sourced from one shared constants module and the line-length limit equal to the editor configuration (verified: eslint-plugin-oxlint 1.89).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/**`, `oxlint.config.jsonc` · Src: [10], [11]

## 9. Error handling

- **[CODE-EXCEPTIONS-PROPAGATED] Exceptions are never swallowed** — Every `catch` block and `.catch()` callback re-throws with context, returns a typed failure, or records the error and surfaces a localized message.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.ts`, `app/**/*.vue`, `server/**/*.ts`, `shared/**/*.ts` · Src: [12], project: AGENTS.md

## Sources

[1] SonarQube Cloud — Understanding measures and metrics — https://docs.sonarsource.com/sonarqube-cloud/managing-your-projects/metric-definitions/ — fetched 2026-10-31 (current 2026)
[2] SonarSource SonarJS — rule S3776 metadata (JSON) — https://raw.githubusercontent.com/SonarSource/SonarJS/master/sonar-plugin/javascript-checks/src/main/resources/org/sonar/l10n/javascript/rules/javascript/S3776.json — fetched 2026-10-31 (master 2026)
[3] SonarSource eslint-plugin-sonarjs — cognitive-complexity rule source — https://raw.githubusercontent.com/SonarSource/eslint-plugin-sonarjs/master/src/rules/cognitive-complexity.ts — fetched 2026-10-31 (master 2026)
[4] SonarQube Cloud — Understanding quality gates — https://docs.sonarsource.com/sonarqube-cloud/standards/managing-quality-gates/introduction-to-quality-gates.md — fetched 2026-10-31 (current 2026)
[5] Sonar — Cognitive Complexity white paper — https://www.sonarsource.com/resources/cognitive-complexity/ — fetched 2026-10-31 (2021-04-05)
[6] TypeScript — TSConfig Reference — https://www.typescriptlang.org/tsconfig/ — fetched 2026-10-31 (current 2026; typescript 6.0 installed)
[7] TypeScript blog — Announcing TypeScript 6.0 — https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ — fetched 2026-10-31 (2026-03-23; typescript 6.0 installed)
[8] jscpd — README — https://github.com/kucherenko/jscpd — fetched 2026-10-31 (jscpd v5)
[9] jscpd — The config file — https://jscpd.dev/reference/config-file — fetched 2026-10-31 (jscpd v5)
[10] typescript-eslint — Shared Configs — https://typescript-eslint.io/users/configs/ — fetched 2026-10-31 (docs v8.72; library 8.66 installed)
[11] eslint-plugin-oxlint — README — https://github.com/oxc-project/eslint-plugin-oxlint — fetched 2026-10-31 (library 1.89)
[12] Refactoring Guru — Code Smells catalog — https://refactoring.guru/refactoring/smells — fetched 2026-10-31 (catalog 2014–2026)
[13] typescript-eslint — Rules overview — https://typescript-eslint.io/rules/ — fetched 2026-10-31 (docs v8.72; library 8.66 installed)
[14] Google eng-practices — What to look for in a code review — https://google.github.io/eng-practices/review/reviewer/looking-for.html — fetched 2026-10-31 (current 2026)
