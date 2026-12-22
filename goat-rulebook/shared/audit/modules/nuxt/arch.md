# ARCH — nuxt module

## Layering and dependency direction

- **[ARCH-RUNTIME-BOUNDARIES-ENFORCED] Cross-runtime boundaries hold and are enforced** — No app module imports server code and no server module imports app code, and each cross-runtime boundary is enforced by a tool rule at error level or explicitly listed in the architecture guide as enforced by convention and review only.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision

## File placement and naming

- **[ARCH-LAYER-CATEGORY-MATCHES-RESPONSIBILITY] Layer category matches responsibility** — Each composable and utility sits in the layer category the documented architecture assigns to its responsibility, and composable directories contain only composables.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-CONTRACT-COMPONENTS-TYPES-COMPANION] Contract-bearing units have a types companion** — Every component that declares props, emits, slots or exposed members, and every server handler with a request or response contract, defines that contract in a colocated types companion, and a contract-free component has none.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-REGISTRATIONS-SURVIVE-MOVES] Framework registrations survive moves** — After a page, layout or component move, the built app serves the same public paths, resolves the same layouts and renders content components under the names their content uses.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: project: @decision

## Cohesion

- **[ARCH-PRESENTATION-CHILDREN-PROPS-EMITS] Presentation children use props and emits** — A presentation child receives displayed data through props and reports user intent through emits, and only feature-owning components read stores or shared state, with no pass-through prop chain created solely to hide a shared-state read.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-UNIT-SIZE-BUDGETS] Components and composables respect size budgets** — No component, composable or composable return surface exceeds the documented size budgets.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4], project: @decision

## Sources

[1] dependency-cruiser — README — https://github.com/sverweij/dependency-cruiser — fetched 2026-10-31 (main)
[2] dependency-cruiser — Rules reference — https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md — fetched 2026-10-31 (main)
[3] Refactoring Guru — Code Smells catalog — https://refactoring.guru/refactoring/smells — fetched 2026-10-31 (2014–2026)
[4] Vue.js — Composables — https://vuejs.org/guide/reusability/composables.html — fetched 2026-10-31 (Vue 3 docs)
