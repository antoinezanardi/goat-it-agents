# ARCH — typescript module

## Layering and dependency direction

- **[ARCH-MODULE-IMPORT-GRAPH-ACYCLIC] The import graph is acyclic** — No runtime import cycle exists in the project module graph (type-only cycles tolerated) and no production module is unreachable; the cycle-detection gate stays enabled with no lazy forward-reference workaround, and any adopted cycle or orphan tool is configured to fail on both.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [2], [3], project: @decision
- **[ARCH-AIM-FITNESS-CHECKS-BLOCKING] Architecture fitness checks block the build** — The documented dependency-direction, cycle and orphan checks run on every change and fail the build on violation, with no baseline of tolerated violations and no disabled cycle detection.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [4], [2], [5], project: @decision
- **[ARCH-ENTRYPOINTS-STAY-THIN] Entrypoints stay thin** — Framework and process entrypoints hold only composition, registration, dispatch or lifecycle glue and delegate behaviour to covered units; they contain no business logic, routing decision or persistence access.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision

## File placement and naming

- **[ARCH-NARROWEST-PRODUCTION-OWNER] Types, constants and helpers sit at their narrowest owner** — A type, constant or helper sits beside its only production consumer and moves to the narrowest common owner only when two or more production units consume it; test-only imports never justify the move, and the documented exceptions apply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-FOLDER-ARTIFACT-COMPOSITION-RULES] Folders follow the documented artifact-composition rules** — Each folder follows the documented composition rules for its artifact families and spec-bearing units.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision

## Duplicated domain rules

- **[ARCH-ONE-SOURCE-PER-DOMAIN-RULE] One source per domain rule and constant** — Each domain invariant, shared domain string (closed value sets excepted, owned by the value-list check) and value used by more than one module or runtime is defined once in its documented owning location and imported by every consumer, with no production file repeating a literal another module owns.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [6], project: @decision

## Path aliases and imports

- **[ARCH-ALIAS-IMPORTS-RELATIVE-FORBIDDEN] Source and test imports use aliases, never relative paths** — Source and test files of every package in the repository import through registered path aliases and no relative specifier appears, with only the documented exemptions.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], project: @decision
- **[ARCH-ALIAS-REGISTRIES-AGREE-TOOLING-CONFIGS] Alias registries agree across build, typecheck and test tooling** — Every registered path alias resolves in every build, type-check and test configuration that needs it, and a new alias is registered in all of them in the same change.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [8], project: @decision
- **[ARCH-ALIAS-VOCABULARY-MINIMAL] The alias vocabulary stays minimal** — Path aliases are limited to the documented set, a general cross-cutting alias plus dedicated aliases only for documented areas such as bounded contexts and test areas: no alias is added for an existing area solely for readability, and a new alias requires an approved design.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision

## Sources

[1] eslint-plugin-import-x — no-cycle: https://github.com/un-ts/eslint-plugin-import-x/blob/master/docs/rules/no-cycle.md (fetched 2026-11-04)
[2] dependency-cruiser — Rules reference — https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md — fetched 2026-10-31 (main)
[3] dependency-cruiser — configs/recommended.cjs — https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/configs/recommended.cjs — fetched 2026-10-31 (main)
[4] dependency-cruiser — README — https://github.com/sverweij/dependency-cruiser — fetched 2026-10-31 (main)
[5] Knip — Issue Types — https://knip.dev/reference/issue-types — fetched 2026-10-31 (knip v6)
[6] Refactoring Guru — Code smells: https://refactoring.guru/refactoring/smells (fetched 2026-11-04)
[7] eslint-plugin-import-x — no-restricted-paths: https://github.com/un-ts/eslint-plugin-import-x/blob/master/docs/rules/no-restricted-paths.md (fetched 2026-11-04)
[8] TypeScript — TSConfig reference: https://www.typescriptlang.org/tsconfig/ (fetched 2026-11-04)
