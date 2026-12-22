# ARCH — testing module

## Test placement

- **[ARCH-UNIT-SPECS-COLOCATED-SOURCE] Unit specs sit beside their source** — Every unit spec is colocated beside its source using the documented spec filename form; no mirrored source tree exists and no production file is tested from a distant folder.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision
- **[ARCH-SPECS-COLOCATED-DATA-FILES-EXEMPT] Data-only files carry no spec and test assets stay in test areas** — Constants, types and other files documented as data-only carry no spec, and shared mocks, test-data factories and acceptance assets stay in the documented test areas.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-MOCK-CONTEXT-BOUNDARY-LAYOUT] Mocks live in the documented layout** — Every mock factory follows the documented directory layout, is injected as a test double and is never imported by production code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-TEST-DATA-FACTORY-LAYER-LAYOUT] Test-data factories live in the documented layout** — Every test-data factory follows the documented folder layout and naming signature.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-ACCEPTANCE-ASSETS-FEATURES-SUPPORT-SPLIT] Acceptance assets follow the features/support split** — Acceptance features, step definitions and support assets follow the documented features/support split, and generated reports and logs stay out of the audited source set.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision

## Sources

[1] NestJS — Testing: https://docs.nestjs.com/fundamentals/unit-testing (fetched 2026-11-04)
