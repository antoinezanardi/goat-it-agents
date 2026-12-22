# CODE — typescript module

## Type safety

- **[CODE-STRICT-COMPILER-ENABLED] The strict compiler family stays on across every project** — Every compiler project and generated type context resolves every flag of the documented strict compiler family to enabled, and any deliberate omission from the family is a recorded decision.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[CODE-TS7-READINESS] No deprecated compiler options** — No compiler configuration, hand-written or framework-generated, sets an option deprecated in TS 6.0 and removed in 7.0, uses a compiler option deprecated by the installed major or silences deprecations, and every hand-written configuration lists its ambient packages explicitly (verified: typescript 6.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [1], [3], project: @decision
- **[CODE-EXPLICIT-ANY-ABSENT] Explicit any usage is absent from production and test source** — No annotation, assertion, array type, generic argument or default type uses explicit any; the rules banning it are enforced at error level and untrusted values start as unknown.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], project: @decision
- **[CODE-NON-NULL-ASSERTIONS-ABSENT] Assertions are not used to silence the compiler** — No expression uses a non-null assertion, a double cast or a narrowing type assertion to silence the compiler, except documented exceptions carrying the documented justification; the rules banning these constructs are enforced at error level.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], project: @decision
- **[CODE-TYPE-ESCAPE-HATCHES-JUSTIFIED] Type escape hatches are absent or justified** — Source contains no type-ignore or type-check-skip directive, any expected-error directive states its reason, the suppression rule is enforced at error level, and no temporary cast exists without the documented disable-directive pair.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], project: @decision
- **[CODE-UNTRUSTED-VALUES-UNKNOWN-NARROWED] Untrusted values are unknown until narrowed** — Untrusted values enter as unknown and are narrowed by a runtime check, schema parse or type guard before use; no catch clause annotates its variable with a concrete type.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], project: @decision
- **[CODE-TYPE-ALIASES-PREFERRED] Type aliases are preferred and primitives are not wrapped** — Object shapes use type aliases rather than interfaces, no alias merely wraps a primitive, and type-only imports are used only for symbols never read at runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision

## Function and class conventions

- **[CODE-FUNCTION-RETURN-TYPES-DECLARED] Every function declares its return type** — Every function, method, mapper, helper and guard declares an explicit return type; only the documented exemptions apply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CODE-CLASS-MEMBER-ACCESSIBILITY-DECLARED] Every class member declares accessibility** — Every field, method, accessor and static member of a class declares explicit accessibility, and the member-accessibility rule is enforced at error level.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CODE-FUNCTION-LENGTH-LIMITED] Functions stay within the documented length limit** — Every production function stays within the documented line limit, with only the documented overrides, and the function-length rule is enforced at error level in every configured linter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [6], [7], project: @decision
- **[CODE-FUNCTION-PARAMETER-BUDGET] Functions respect the positional-parameter budget** — No production function exceeds the documented positional-parameter budget; related parameters beyond it form a typed options object.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [7], project: @decision
- **[CODE-LINE-LENGTH-LIMITED] Lines stay within the documented character limit** — Every line stays within the documented character limit, with only the documented exceptions, and the limit remains enforced by the style configuration.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], project: @decision
- **[CODE-SWITCH-STATEMENTS-ABSENT] Switch statements are not used** — No switch statement or case clause exists; every union is handled through a documented alternative, and the restriction is enforced by lint.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [7], project: @decision
- **[CODE-TYPED-LOOKUP-MAPS-DISCRIMINANTS] Typed lookup maps for discriminants** — A mapping over a union uses an exhaustively typed lookup object that fails to compile when a member is added, and no conditional chain exceeds the documented branch limit on one discriminant.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [4], project: @decision
- **[CODE-TERNARIES-PURE-VALUE] Ternaries assign values only** — Every conditional expression produces a value and is never used for a side effect or statement; nested and multi-line ternaries are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [7], project: @decision
- **[CODE-BOUNDED-NESTING] Bounded nesting** — No function body and no template nests control structures beyond the documented depth limits, and the depth rule is enabled in every configured linter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [8], project: @decision
- **[CODE-LINT-LEVEL-COGNITIVE-COMPLEXITY] Cognitive complexity enforced at lint level** — A cognitive-complexity lint rule runs in the lint gate with a threshold not above the documented budget, so a violation fails locally before any later analysis.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [9], [8], project: @decision

## Naming

- **[CODE-BOOLEAN-NAMES-ALLOWED-PREFIX] Boolean names carry an allowed prefix** — Every boolean variable, property and parameter starts with one of the documented allowed prefixes, and no documented prohibited name is used without a prefix.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CODE-CASING-ARTIFACT-TYPE] Casing follows the artifact type** — Files, directories, classes, types, members and exported constants use the documented casing for their artifact kind, and the naming-convention rules are enforced at error level with no per-file override relaxing them for production code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [5], project: @decision
- **[CODE-DOMAIN-MEANING-NAMES] Names state domain meaning** — Exported and domain-level names use the documented project vocabulary and state their domain meaning; abbreviations beyond documented exceptions and generic placeholders never replace a domain name.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision
- **[CODE-ARTIFACT-SUFFIX-ROLE] Artifact suffixes match their role** — Every artifact name uses the documented suffix for its role, and the spec filename rule stays enabled.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [5], project: @decision
- **[CODE-CONSTANT-CASING-UNIT-SUFFIX] Constants use the documented casing and carry their unit** — Every numeric limit, duration or size constant uses the documented upper-case naming with a unit suffix; bare time or size names are absent.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision

## Exports and imports

- **[CODE-TRAILING-EXPORT-BLOCK] Exports follow the documented export convention** — Declarations are exported in the documented form and position, including the documented convention for classes and wrapped declarations.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CODE-NAMED-EXPORT-MODULES] No default exports, barrels or re-export-only files** — Production modules use named exports only; no default export, barrel file, re-export-only file, symbol-aliasing export or type re-export exists except documented package-entrypoint and framework- or tooling-required exceptions, types are imported from their canonical source, and the rules enforcing this are at error level over all production source and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: [4], [6], [10], project: @decision
- **[CODE-IMPORT-GROUP-ORDER] Imports use the documented group order** — Imports are separated by blank lines into the documented groups in the documented order; no file interleaves groups or sorts alphabetically across them.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], [11], project: @decision
- **[CODE-DUPLICATE-NAMESPACE-FREE-IMPORTS] Imports are duplicate-free and namespace-free** — Duplicate-import and self-import rules are enforced at error level, and namespace imports are absent from production code and appear in tests only where spying on a module export requires them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [5], project: @decision
- **[CODE-CLASS-FILE-SINGLE-CLASS] One class per file, no loose class-file artifacts** — A class file contains only its class and imports; module-level constants, types and helpers live in the documented nearest kind folder, and the one-class-per-file rule is enforced at error level with documented exceptions only.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CODE-SIDE-EFFECT-IMPORTS-BOOTSTRAP] Side-effect imports are limited to bootstrap prerequisites** — Only documented bootstrap side-effect imports are allowed; production modules otherwise import only symbols they use.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], project: @decision

## Constants and literals

- **[CODE-MAGIC-NUMBERS-ABSENT] Magic numbers are absent outside the documented exceptions** — No numeric literal outside the documented ignored set appears in production code; numeric limits, ports, retry counts and sizes come from named constants, and the magic-number rule is enforced at error level in every configured linter with only documented overrides.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: [5], [6], [4], project: @decision
- **[CODE-DOMAIN-LITERALS-NAMED-CONSTANTS] Domain identifiers come from named constants** — Storage keys, identifiers, route paths, locale codes, error codes, log event names and API paths come from named constants or published schema value lists rather than inline literals.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4]
- **[CODE-LIMIT-DURATION-CONSTANTS] Limits and durations live in the nearest constants file** — Every numeric limit, duration, retry count or buffer size is declared once in the nearest documented constants file and imported by consumers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[CODE-DUPLICATED-LITERALS-EXTRACTED] Duplicated literals and configuration are extracted** — An identical literal array, object, regular expression, default value or configuration block used in two or more production files is defined once in a constants module or pure helper and imported, and any configured rule detecting it is at error level over all production source and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision
- **[CODE-ONE-IMPLEMENTATION-PER-CONCERN] One implementation per concern** — Each concern covered by a documented shared helper has exactly one implementation, and no change re-implements it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision

## Dead code and hygiene

- **[CODE-PLAIN-COMMENT-POLICY] Comments follow the documented policy** — Source files contain only the comment forms the documented comment policy allows.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], project: @decision
- **[CODE-COMMENTED-UNREACHABLE-CODE-ABSENT] No commented-out or unreachable code** — Source contains no commented-out code, constant-false branch, dead branch after exhaustive narrowing or statement after `return` or `throw`; no compiler configuration permits unreachable code, and the rules detecting unreachable, constant-condition and unnecessary-condition code are enforced at error level.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [4], [11], [7], project: @decision
- **[CODE-UNUSED-CODE-CONFIG-ABSENT] No dead code or dead lint configuration** — The documented dead-code scan reports zero unused files, exports, exported types, enum members and duplicate exports (framework-discovered entries justified), every production module is reachable from an entrypoint, and every lint configuration file, shared lint constant and override glob is used or matches at least one tracked file.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [6], [12], project: @decision
- **[CODE-EMPTY-PLACEHOLDER-FILES-ABSENT] No empty or placeholder files** — No empty file, empty export block, uncalled stub function or placeholder module exists in the source or tests of any package of the repository, and the empty-file rule is enforced at error level.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [5], project: @decision

## Lint governance

- **[CODE-LINT-TYPECHECK-GATES-GREEN] Lint and typecheck gates are green** — The documented lint command and the documented type-check command each exit successfully with zero errors, zero warnings and zero diagnostics, no linter reports an unknown, missing or crashing rule, and the type-check command is the project type gate wherever the framework build does not type-check.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: high · Src: [4], [5], [13], project: @decision
- **[CODE-TYPE-AWARE-LINT-TIER] Type-aware lint tier** — Every configured linter runs its TypeScript rules with type information, and every rule of the strict and stylistic type-checked presets, plus documented extra type-aware rules, is at error level or off only because another configured linter enforces it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [13], [4], project: @decision
- **[CODE-LINT-SCOPE-COMPLETE] Lint scope complete** — Every configured linter ignores only generated, vendored or tool-output paths; no source, script, configuration or test directory is ignored.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [13]
- **[CODE-DISABLE-DIRECTIVE-RULE-FORMAT] Disable directives use the documented rule-specific format** — Every lint-disable directive names specific rules and is preceded by the documented justification comment; production code has no file-level, block-level or rule-less directive unless a recorded decision approves the instance.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: [5], project: @decision
- **[CODE-DISABLE-DIRECTIVE-DENSITY] Disable-directive density never grows** — The number of lint-disable directives relative to source size never exceeds the value recorded by the previous audit.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: project: @decision
- **[CODE-LINT-RULE-INVENTORY-COMPLETE] Lint rule inventory complete** — The documented rule-inventory check exits successfully: every rule exposed by each installed linter it covers, outside documented exclusions, is explicitly enabled or disabled in the lint configuration.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [5], project: @decision
- **[CODE-NO-CROSS-LINTER-DRIFT] No cross-linter drift** — Where more than one linter runs, they are wired in the documented order and override precedence, a rule configured in several has identical severity and options, and shared thresholds come from one source.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [6], [13], [14], project: @decision

## Error handling

- **[CODE-CAUGHT-VALUES-NARROWED] Caught values are narrowed before use** — A caught value is typed unknown and narrowed with an instance check or type guard before reading any property, and the unknown-catch-variable rule is enforced at error level.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], project: @decision
- **[CODE-ERROR-INSTANCES-EXCLUSIVELY-THROWN] Only Error instances are thrown** — Only Error instances are thrown or passed to promise rejection; no string, object or other bare value is thrown.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision
- **[CODE-ONE-FAILURE-CONTRACT-PER-MODULE] One failure contract per module** — Each module's operations either always throw or always return the documented typed result, and no module mixes error swallowing with typed failures.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision
- **[CODE-FLOATING-PROMISES-ABSENT] Promises are never left floating** — Every promise is awaited, returned or explicitly discarded with `void`, the floating-promise, misused-promise, catch-or-return and always-return rules are enforced at error level, and no async function lacks an await.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [4], project: @decision

## Documentation comments

- **[CODE-PUBLIC-TSDOC-BLOCKS] Public logic surfaces carry the documented doc blocks** — Every public logic surface in the documented doc-comment scope carries its required block in the documented style and no excluded surface does; each block documents what the signature cannot express (side effects, lifecycle, invariants, failure behaviour, units, fallbacks) without restating names or types.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [11], project: @decision

## Sources

[1] TypeScript — TSConfig reference: https://www.typescriptlang.org/tsconfig/ (fetched 2026-11-04)
[2] TypeScript blog — Announcing TypeScript 6.0: https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ (fetched 2026-11-04)
[3] TypeScript blog index — https://devblogs.microsoft.com/typescript/ — fetched 2026-10-31 (TS 7.0 2026-07-08, TS 7.1 beta 2026-10-20)
[4] typescript-eslint — Rules overview: https://typescript-eslint.io/rules/ (fetched 2026-11-04)
[5] Oxlint — Documentation: https://oxc.rs/docs/guide/usage/linter.html (fetched 2026-11-04)
[6] ESLint — Configuration files: https://eslint.org/docs/latest/use/configure/configuration-files (fetched 2026-11-04)
[7] Refactoring Guru — Code smells: https://refactoring.guru/refactoring/smells (fetched 2026-11-04)
[8] SonarSource eslint-plugin-sonarjs — cognitive-complexity rule source — https://raw.githubusercontent.com/SonarSource/eslint-plugin-sonarjs/master/src/rules/cognitive-complexity.ts — fetched 2026-10-31 (master 2026)
[9] SonarSource SonarJS — rule S3776 metadata (JSON) — https://raw.githubusercontent.com/SonarSource/SonarJS/master/sonar-plugin/javascript-checks/src/main/resources/org/sonar/l10n/javascript/rules/javascript/S3776.json — fetched 2026-10-31 (master 2026)
[10] Node.js — Packages (`type`, `exports`, subpath imports): https://nodejs.org/api/packages.html (fetched 2026-11-04)
[11] Google engineering practices — What to look for in a code review: https://google.github.io/eng-practices/review/reviewer/looking-for.html (fetched 2026-11-04)
[12] Knip — Issue Types — https://knip.dev/reference/issue-types — fetched 2026-10-31 (knip v6)
[13] typescript-eslint — Shared Configs — https://typescript-eslint.io/users/configs/ — fetched 2026-10-31 (docs v8.72; library 8.66 installed)
[14] eslint-plugin-oxlint — README — https://github.com/oxc-project/eslint-plugin-oxlint — fetched 2026-10-31 (library 1.89)
