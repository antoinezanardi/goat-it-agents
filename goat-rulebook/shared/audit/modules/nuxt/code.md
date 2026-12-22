# CODE — nuxt module

## SFC and composable conventions

- **[CODE-SFC-STRUCTURE-IDENTITY] SFC structure and component identity** — Every single-file component follows the documented structure: the documented script form and block order, a multi-word component name matching its filename (documented exceptions only), and scoped component styles with global styles confined to documented locations.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[CODE-TYPED-COMPONENT-CONTRACT] Typed component contract and simple templates** — Props, emits, slots and exposed members are declared through type-based macros from the component contract types, every emitted event is declared, and templates contain no chained calls, multi-step expressions or inline business logic, each computed value performing one derivation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [3], project: @decision
- **[CODE-STABLE-V-FOR-KEYS] Stable list keys and no conditional with list** — Every list render binds its key to a stable domain identity (never an index, an index-derived composite or a random value), a conditional directive and a list directive never sit on the same element, and the rules enforcing both are at error level over every component file and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[CODE-COMPOSABLE-RETURN-CONTRACT] Composable return contract** — Every composable is a named `use*` function whose explicit return annotation references a named type from its colocated types file, and it returns a plain object of refs, computed refs and functions, never a reactive object.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], project: @decision

## Dead code and hygiene

- **[CODE-NO-UNUSED-COMPONENT-CSS] No unused component CSS** — Every selector in a component style block matches a class, attribute or element of that component's template, and every global class is referenced.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1]

## Sources

[1] Vue.js Style Guide — Priority A: Essential — https://vuejs.org/style-guide/rules-essential — fetched 2026-10-31 (current 2026; vue 3.5)
[2] Vue.js Style Guide — Priority B: Strongly Recommended — https://vuejs.org/style-guide/rules-strongly-recommended — fetched 2026-10-31 (current 2026; vue 3.5)
[3] Vue.js Style Guide — Priority D: Use with Caution — https://vuejs.org/style-guide/rules-use-with-caution — fetched 2026-10-31 (current 2026; vue 3.5)
[4] Vue.js — Composables — https://vuejs.org/guide/reusability/composables.html — fetched 2026-10-31 (current 2026; vue 3.5)
