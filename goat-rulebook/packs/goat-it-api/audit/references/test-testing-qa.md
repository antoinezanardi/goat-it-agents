# TEST — Testing & QA

Effectiveness and reliability of the Goat It API test suites: the unit layer across production modules, the coverage gate and what exclusions hide, mutation testing and its committed incremental state, the acceptance suite against the production build and sandboxed database, mocks and generated test data, the mandatory quality gates and hooks, determinism, isolation, assertion quality and tooling drift. Per-file spec, step, DataTable, fixture and payload conventions are owned by `/lint-unit-tests` and `/lint-acceptance-tests`; this category audits the strategy, coverage, mutation, acceptance infrastructure, gates and test-quality outcomes, never the mechanical lint rules. Diff mode uses only the strategy checks `[TEST-EVERY-ROUTE-SCENARIO]`, `[TEST-USER-BEHAVIOUR-SCENARIO]` and `[TEST-BUG-FIX-REGRESSION]`.

**Decision doc:** `docs/unit-tests.md` / `docs/acceptance-tests.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** framework wiring, DI metadata and module composition correctness → STACK · domain invariants and error classification → LOGIC · CI job graph, required checks and artifact retention → CICD · dependency and secret scanning → SUP · runtime log operation and alerting → OPS · documentation drift outside the testing guides → DOCS · per-file spec and step conventions → `/lint-unit-tests` and `/lint-acceptance-tests` (the audit checks the outcomes, not the lint mechanics)

## Contents

- [1. Unit test quality](#1-unit-test-quality)
- [2. Mutation testing](#2-mutation-testing)
- [3. Acceptance testing](#3-acceptance-testing)
- [4. Strategy and risk coverage](#4-strategy-and-risk-coverage)
- [5. Mocks and test data](#5-mocks-and-test-data)
- [Sources](#sources)

## 1. Unit test quality

- **[TEST-PRODUCTION-MODULE-WIRING-TEST] Every production module has a wiring test** — Every production module in coverage scope has a co-located wiring test that compiles the real module graph, resolves every registered controller and use case, and asserts multi-dependency injection without requiring forward references or cycles.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.module.ts`, `src/**/*.module.spec.ts` · Src: [5], [8], project: docs/unit-tests.md, project: docs/architecture.md §8.1, project: docs/architecture.md §10
- **[TEST-UNIT-SPECS-COLOCATED-SOURCE-ONLY] The runner includes only co-located specs** — The unit test runner is configured once at the repository root and includes only co-located unit specs under production source.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/vitest/vitest.config.ts`, `src/**/*.spec.ts`, `tests/unit/setup/**` · Src: [1], [5], project: docs/unit-tests.md
- **[TEST-UNIT-TEST-NAME-BEHAVIOUR-SENTENCE] Test names state behaviour before trigger** — Every unit test name states the expected behaviour before its trigger and ends with a period.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.spec.ts` · Src: [1], project: docs/unit-tests.md

## 2. Mutation testing

- **[TEST-MUTATION-TEST-PRODUCTION-SOURCE] Mutation testing covers production source** — The mutation configuration targets production source, excludes specs and documented non-executable classes, and keeps static mutants in scope with the same runner configuration as unit tests.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/stryker/stryker.config.mjs`, `package.json` · Src: [2], [4], project: docs/unit-tests.md
- **[TEST-MUTATION-SCORE-THRESHOLD-GATE] Mutation score gates the build at the documented threshold** — The documented mutation-score threshold breaks the build on any surviving mutant, and the CI configuration enforces the same threshold.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/stryker/stryker.config.mjs`, `configs/stryker/stryker-ci.config.mjs` · Src: [2], [3], project: docs/unit-tests.md
- **[TEST-INCREMENTAL-MUTATION-STATE-PRESERVATION] Incremental mutation state is preserved and committed** — Tracked incremental mutation state is preserved and reported with the change it reflects, never reverted or replaced with an older copy after any gate.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/mutation/incremental/incremental.json`, `configs/stryker/stryker.config.mjs` · Src: [3], project: AGENTS.md, project: docs/unit-tests.md
- **[TEST-MUTATION-COVERAGE-EXCLUSION-PARITY] Mutation exclusions mirror coverage exclusions** — Mutation and coverage exclusions cover the same documented non-executable file classes, with no class silently exempt from both gates.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/stryker/stryker.config.mjs`, `configs/vitest/vitest.config.ts` · Src: [2], project: docs/architecture.md §10, project: docs/unit-tests.md
- **[TEST-LOCAL-CI-MUTATION-COMMAND-SEPARATION] Local and CI mutation commands are distinct** — The workspace exposes distinct documented commands for incremental local mutation runs, forced full runs and CI runs, so local execution cannot overwrite the committed CI mutation state.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `docs/ci-cd.md` · Src: [2], [3], project: docs/unit-tests.md
- **[TEST-SURVIVING-MUTANT-TRIAGE] Surviving mutants are triaged, never suppressed blindly** — Every surviving mutant is triaged as a missing assertion or recorded equivalent; no mutation-suppression directive exists without a recorded one-line justification.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2], [6], project: docs/unit-tests.md

## 3. Acceptance testing

- **[TEST-ACCEPTANCE-FIXTURE-DEPENDENCY-REGISTRATION] Acceptance fixtures are registered with resolved dependencies** — Every acceptance fixture set is registered with its dependencies, and fixture dependency resolution is recursive, rejects cycles and writes new domains through the registered inserter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/support/fixtures/**` · Src: [1], project: docs/acceptance-tests.md
- **[TEST-ACCEPTANCE-PAYLOAD-DETERMINISTIC-REGISTRY-KEY] Acceptance payloads are deterministic and registry-addressed** — Every acceptance payload is deterministically generated with explicit overrides and registered under its documented registry key.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/support/payloads/**` · Src: [1], project: docs/acceptance-tests.md

## 4. Strategy and risk coverage

- **[TEST-API-ROUTE-SUCCESS-SCENARIO] Every documented route has a success scenario** — Every route in the documented inventory has at least one acceptance scenario that sends a real HTTP request and asserts the documented success status and response shape.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/**` · Src: [7], project: docs/api-contract.md
- **[TEST-API-BEHAVIOUR-SCENARIO-STATUS-BODY] API behaviour scenarios assert status and body** — Every change that adds or alters observable API behaviour adds or updates its feature with a success scenario and at least one key failure scenario asserting status and body.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/**/*.feature`, `src/contexts/**/*.controller.ts` · Src: [6], project: AGENTS.md, project: docs/acceptance-tests.md

## 5. Mocks and test data

- **[TEST-LEVEL-MOCK-BOUNDARIES] Each test level mocks only its documented boundary** — Each test level mocks only its documented boundary: use cases mock the repository port or published use case, controllers mock the use case, repositories mock the ODM model or collection, and acceptance tests exercise the running server over HTTP against a live database instance.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.spec.ts`, `tests/acceptance/**` · Src: project: docs/architecture.md §10, project: AGENTS.md

## Sources

[1] JavaScript & Node.js testing best practices: https://github.com/goldbergyoni/javascript-testing-best-practices (fetched 2026-11-04)
[2] Configuration | StrykerJS: https://stryker-mutator.io/docs/stryker-js/configuration/ (fetched 2026-11-04)
[3] Incremental | StrykerJS: https://stryker-mutator.io/docs/stryker-js/incremental/ (fetched 2026-11-04)
[4] Vitest Runner | StrykerJS: https://stryker-mutator.io/docs/stryker-js/vitest-runner/ (fetched 2026-11-04)
[5] Testing | NestJS: https://docs.nestjs.com/fundamentals/testing (fetched 2026-11-04)
[6] The Practical Test Pyramid: https://martinfowler.com/articles/practical-test-pyramid.html (fetched 2026-11-04)
[7] RFC 9110 — HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110.html (fetched 2026-11-04)
[8] NestJS — Testing: https://docs.nestjs.com/fundamentals/unit-testing (fetched 2026-11-04)
