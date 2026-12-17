# TEST — Testing & QA

Effectiveness and reliability of the Goat It API test suites: the unit layer across production modules, the coverage gate and what exclusions hide, mutation testing and its committed incremental state, the acceptance suite against the production build and sandboxed database, mocks and generated test data, the mandatory quality gates and hooks, determinism, isolation, assertion quality and tooling drift. Per-file spec, step, DataTable, fixture and payload conventions are owned by `/lint-unit-tests` and `/lint-acceptance-tests`; this category audits the strategy, coverage, mutation, acceptance infrastructure, gates and test-quality outcomes, never the mechanical lint rules. Diff mode uses only the strategy checks `[TEST-HTTP-ROUTE-ACCEPTANCE-SCENARIO]`, `[TEST-NEW-API-BEHAVIOUR-SUCCESS-FAILURE-SCENARIO]` and `[TEST-BUG-FIX-REGRESSION-TEST]`.

**Decision doc:** `docs/unit-tests.md` / `docs/acceptance-tests.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** framework wiring, DI metadata and module composition correctness → STACK · domain invariants and error classification → LOGIC · CI job graph, required checks and artifact retention → CICD · dependency and secret scanning → SUP · runtime log operation and alerting → OPS · documentation drift outside the testing guides → DOCS · per-file spec and step conventions → `/lint-unit-tests` and `/lint-acceptance-tests` (the audit checks the outcomes, not the lint mechanics)

## Contents

- [1. Unit test conventions](#1-unit-test-conventions)
- [2. Coverage](#2-coverage)
- [3. Mutation testing](#3-mutation-testing)
- [4. Acceptance testing](#4-acceptance-testing)
- [5. Mocks and faketories](#5-mocks-and-faketories)
- [6. DOD and quality gates](#6-dod-and-quality-gates)
- [7. Test quality](#7-test-quality)
- [8. Test tooling hygiene](#8-test-tooling-hygiene)
- [Sources](#sources)

## 1. Unit test conventions

- **[TEST-UNIT-SUITE-SHARED-CONFIGURATION] Unit suite runs under one shared configuration** — The unit test runner is configured once at the repository root with the shared setup active and includes only co-located unit specs under production source, so bootstrap is not repeated per spec.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/vitest/vitest.config.ts`, `src/**/*.spec.ts`, `tests/unit/setup/**` · Src: [1], [11], project: docs/unit-tests.md
- **[TEST-UNIT-TEST-SINGLE-ASSERTION] Unit tests carry one assertion each** — Each unit test case contains exactly one assertion, so a failure identifies the single violated expectation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.spec.ts` · Src: [1], project: docs/unit-tests.md
- **[TEST-UNIT-TEST-NAME-CONVENTION] Unit test names follow the documented convention** — Every unit test name follows the documented behaviour-first naming contract, states the expected behaviour before its trigger, ends with a period and names no implementation step.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/**/*.spec.ts` · Src: [1], project: docs/unit-tests.md
- **[TEST-PRODUCTION-MODULE-WIRING-TEST] Every production module has a wiring test** — Every production module in coverage scope has a co-located wiring test that compiles the real module graph, resolves every registered controller and use case, and asserts multi-dependency injection without requiring forward references or cycles.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.module.ts`, `src/**/*.module.spec.ts` · Src: [11], project: docs/unit-tests.md

## 2. Coverage

- **[TEST-PRODUCTION-SOURCE-FILE-COVERAGE] Coverage includes every production source file** — Coverage collection includes every production source file, including files never imported during a run, so no unimported file escapes the coverage threshold.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/vitest/vitest.config.ts` · Src: [2], [12], project: docs/unit-tests.md
- **[TEST-COVERAGE-METRIC-THRESHOLD-GATE] Every coverage metric is gated at the documented threshold** — The documented coverage threshold applies to statements, branches, functions and lines with no lines-only substitute or per-file relaxation.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/vitest/vitest.config.ts` · Src: [2], [3], project: docs/unit-tests.md
- **[TEST-COVERAGE-EXCLUSION-NARROW-AUTHORITATIVE] Coverage exclusions are narrow and authoritative** — Coverage exclusions are limited to the documented non-executable file classes, remain the single authoritative list and exclude no class that carries executable logic.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/vitest/vitest.config.ts`, `docs/unit-tests.md` · Src: [2], [3], project: docs/architecture.md §10, project: docs/unit-tests.md
- **[TEST-COVERAGE-SCOPE-SPEC-INVENTORY-MATCH] Coverage scope and spec inventory agree** — Every non-excluded production source file has a co-located unit spec, and exclusions are file-scoped rather than directory-wide.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts`, `src/**/*.spec.ts`, `configs/vitest/vitest.config.ts` · Src: [2], project: docs/architecture.md §10, project: docs/unit-tests.md
- **[TEST-COVERAGE-IGNORE-HINT-ABSENCE] No coverage ignore hints hide production code** — No production source file carries a coverage-ignore annotation; untestable declarations belong to a documented excluded file class.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.ts` · Src: [2], project: docs/unit-tests.md

## 3. Mutation testing

- **[TEST-MUTATION-TEST-PRODUCTION-SOURCE] Mutation testing covers production source** — The mutation configuration targets production source, excludes specs and documented non-executable classes, and keeps static mutants in scope with the same runner configuration as unit tests.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/stryker/stryker.config.mjs`, `package.json` · Src: [5], [7], project: docs/unit-tests.md
- **[TEST-MUTATION-SCORE-THRESHOLD-GATE] Mutation score gates the build at the documented threshold** — The documented mutation-score threshold breaks the build on any surviving mutant, and the CI configuration enforces the same threshold.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/stryker/stryker.config.mjs`, `configs/stryker/stryker-ci.config.mjs` · Src: [5], [6], project: docs/unit-tests.md
- **[TEST-INCREMENTAL-MUTATION-STATE-PRESERVATION] Incremental mutation state is preserved and committed** — Tracked incremental mutation state is preserved and reported with the change it reflects, never reverted or replaced with an older copy after any gate.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/mutation/incremental/incremental.json`, `configs/stryker/stryker.config.mjs` · Src: [6], project: AGENTS.md, project: docs/unit-tests.md
- **[TEST-MUTATION-COVERAGE-EXCLUSION-PARITY] Mutation exclusions mirror coverage exclusions** — Mutation and coverage exclusions cover the same documented non-executable file classes, with no class silently exempt from both gates.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/stryker/stryker.config.mjs`, `configs/vitest/vitest.config.ts` · Src: [5], project: docs/architecture.md §10, project: docs/unit-tests.md
- **[TEST-LOCAL-CI-MUTATION-COMMAND-SEPARATION] Local and CI mutation commands are distinct** — The workspace exposes distinct documented commands for incremental local mutation runs, forced full runs and CI runs, so local execution cannot overwrite the committed CI mutation state.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `docs/ci-cd.md` · Src: [5], [6], project: docs/unit-tests.md
- **[TEST-SURVIVING-MUTANT-TRIAGE] Surviving mutants are triaged, never suppressed blindly** — Every surviving mutant is triaged as a missing assertion or recorded equivalent; no mutation-suppression directive exists without a recorded one-line justification.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [5], [12], project: docs/unit-tests.md

## 4. Acceptance testing

- **[TEST-ACCEPTANCE-RUNNER-CONFIGURATION-MATCH] Acceptance runner matches the documented configuration** — The configured acceptance runner matches the documented feature, support, reporting and worker-profile contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/cucumber/**` · Src: [8], [10], project: docs/acceptance-tests.md
- **[TEST-HTTP-ROUTE-ACCEPTANCE-SCENARIO] Every HTTP route has an acceptance scenario** — Every route exposed by the controllers is exercised by at least one acceptance scenario or listed with a reason in the acceptance guide, and route changes update the matching scenario.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.controller.ts`, `tests/acceptance/features/**/*.feature` · Src: [12], project: docs/acceptance-tests.md
- **[TEST-NEW-API-BEHAVIOUR-SUCCESS-FAILURE-SCENARIO] New API behaviour carries success and failure scenarios** — Every change that adds or alters observable API behaviour adds or updates its feature with a success scenario and at least one key failure scenario asserting status and body.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/**/*.feature`, `src/contexts/**/*.controller.ts` · Src: [12], project: AGENTS.md, project: docs/acceptance-tests.md
- **[TEST-BUG-FIX-REGRESSION-TEST] Bug fixes carry a regression test** — Every bug-fix change carries a regression test that fails without the fix and names the fixed condition in its title; any exception is justified in the commit or pull request.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/**/*.ts`, `tests/acceptance/features/**/*.feature` · Src: [1], [12], project: docs/unit-tests.md
- **[TEST-ACCEPTANCE-FIXTURE-DEPENDENCY-REGISTRATION] Acceptance fixtures are registered with resolved dependencies** — Every acceptance fixture set is registered with its dependencies, and fixture dependency resolution is recursive, rejects cycles and writes new domains through the registered inserter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/support/fixtures/**` · Src: [1], project: docs/acceptance-tests.md
- **[TEST-ACCEPTANCE-PAYLOAD-DETERMINISTIC-REGISTRY-KEY] Acceptance payloads are deterministic and registry-addressed** — Every acceptance payload is deterministically generated with explicit overrides and registered under its documented registry key.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/support/payloads/**` · Src: [1], project: docs/acceptance-tests.md
- **[TEST-ACCEPTANCE-WORLD-HOOK-RUN-ISOLATION] Acceptance world and hooks isolate each run** — The acceptance world owns per-run state and lifecycle hooks establish the built app and database before scenarios, reset per-scenario state, print failure diagnostics only on failure and tear down the process and connection after all scenarios.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/support/hooks.ts`, `tests/acceptance/support/types/world.types.ts`, `tests/acceptance/support/helpers/setup/**` · Src: [10], project: docs/acceptance-tests.md
- **[TEST-ACCEPTANCE-SCENARIO-CLEAN-DATABASE] Every acceptance scenario starts from a clean database** — Every acceptance scenario starts from a reset database and depends on no data, ordering or state produced by another scenario or worker.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/support/hooks.ts`, `tests/acceptance/support/helpers/test-database.helpers.ts`, `tests/acceptance/features/**/*.feature` · Src: [13], project: docs/acceptance-tests.md
- **[TEST-RETRY-FLAKINESS-MASK-ABSENCE] Retries never mask flakiness** — Acceptance configuration and commands retry no failed scenario; a scenario that passes only on retry is reported and counted as flaky, never as passed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/cucumber/**`, `.github/actions/acceptance-tests/**` · Src: [10], project: docs/acceptance-tests.md
- **[TEST-ACCEPTANCE-PRODUCTION-BUILD-CONTAINER-DATABASE] Acceptance runs the production build against a containerized database** — The acceptance suite runs against the production build and a locally containerized database pinned to a released image version, never a development server or in-memory database.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `docker/goat-it-api-acceptance-tests/**`, `tests/acceptance/support/helpers/setup/**` · Src: [10], project: docs/ci-cd.md, project: docs/acceptance-tests.md
- **[TEST-STEP-DEFINITION-SUITE-UNAMBIGUOUS] Step definitions are unambiguous across the suite** — No two acceptance step definitions match the same Gherkin text ambiguously, and a new domain step exists only when no shared request step covers the action.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/step-definitions/**/*.ts` · Src: [8], [9], project: docs/acceptance-tests.md
- **[TEST-ACCEPTANCE-FAILURE-ARTIFACT-DIAGNOSABILITY] Acceptance failures are diagnosable from artifacts** — A failed acceptance scenario flushes application logs, records its request and response state and leaves the documented report artifacts, so the failure is diagnosable from run output alone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/support/hooks.ts`, `tests/acceptance/support/helpers/setup/**`, `configs/cucumber/**` · Src: [10], project: docs/acceptance-tests.md

## 5. Mocks and faketories

- **[TEST-SHARED-MOCK-FACTORY-CONTRACT] Shared mock factories follow the documented contract** — Every shared mock factory follows the documented factory contract for naming, override handling and typing against the real contract, with only the documented argument exception.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/unit/utils/mocks/**`, `docs/mocks.md` · Src: [4], project: docs/mocks.md, project: docs/unit-tests.md
- **[TEST-COLLABORATOR-BOUNDARY-MOCK-SCOPE] Mocks sit at the collaborator boundary** — Mocks replace only the collaborator boundary of the subject under test, and no spec mocks the module it exercises or one of that module's own helpers.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.spec.ts`, `tests/unit/utils/mocks/**` · Src: [4], project: docs/architecture.md §10, project: docs/unit-tests.md
- **[TEST-TEST-DATA-FACTORY-CONTRACT] Test-data factories follow the documented contract** — Every test-data factory follows the documented factory signature, generates values and randomizes optional fields, and exposes named exports only.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/shared/utils/faketories/**`, `docs/faketories.md` · Src: [4], project: docs/faketories.md, project: docs/unit-tests.md
- **[TEST-TEST-DATA-FACTORY-SOURCE-MIRROR] Test-data factories mirror source organization** — Test-data factories mirror the source layer organization and path layout, and published-contract factories never mix with internal application factories.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/shared/utils/faketories/**` · Src: [1], project: docs/faketories.md, project: docs/unit-tests.md
- **[TEST-TEST-DATA-FACTORY-DOMAIN-CONSTANT-REUSE] Test-data factories reuse domain constants and helpers** — Test-data factories draw enum-like values and identifiers from the exported domain constants and shared helpers, never hardcoding a value the domain constants already publish.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/shared/utils/faketories/**`, `src/shared/domain/constants/**` · Src: [1], project: docs/faketories.md, project: docs/unit-tests.md
- **[TEST-INLINE-ADHOC-MOCK-DATA-LITERAL-ABSENCE] No ad-hoc mock or test-data literal is built inline** — Specs use the shared mock and test-data factories rather than inline collaborator stubs or domain object literals; a missing factory is added to the shared trees once.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.spec.ts`, `tests/unit/utils/mocks/**`, `tests/shared/utils/faketories/**` · Src: [4], project: docs/unit-tests.md

## 6. DOD and quality gates

- **[TEST-QUALITY-GATE-DOCUMENTED-ORDER] Quality gates run in the documented order for every code change** — Every code change runs the documented quality-gate sequence in order before completion, and a failure resumes the sequence from the failed gate without skipping any gate.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `AGENTS.md`, `package.json`, `docs/ci-cd.md` · Src: [1], project: AGENTS.md
- **[TEST-PRECOMMIT-COMMIT-MESSAGE-HOOK-ENFORCEMENT] Pre-commit and commit-message hooks are enforced** — The pre-commit hook runs the documented blocking checks in order and fails fast through the repository package manager, and the commit-message hook enforces the documented commit-message rules.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.husky/pre-commit`, `.husky/commit-msg`, `package.json` · Src: [1], project: docs/ci-cd.md
- **[TEST-HOOK-BYPASS-ABSENCE] Hooks are never bypassed** — No documented workflow, script, agent command or commit instruction bypasses hooks; hook bypass appears only as a discouraged exception with its consequences stated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `docs/ci-cd.md`, `.github/CONTRIBUTING.md`, `.husky/pre-commit` · Src: [1], project: AGENTS.md
- **[TEST-CONDITIONAL-DEFINITION-DONE-TASK-END] Conditional Definition of Done is evaluated at task end** — At the end of every task, each applicable item in the documented Definition of Done is evaluated and reported, with inapplicable items explicitly marked N/A.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md` · Src: [1], project: AGENTS.md
- **[TEST-NEW-DOMAIN-ACCEPTANCE-INFRASTRUCTURE-UPDATE] New domains update acceptance infrastructure** — Adding a bounded context or collection updates the documented acceptance infrastructure in the same change, and no acceptance helper references an unregistered collection.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/support/types/world.types.ts`, `tests/acceptance/support/fixtures/**`, `tests/acceptance/support/payloads/**` · Src: [1], project: docs/acceptance-tests.md

## 7. Test quality

- **[TEST-OBSERVABLE-BEHAVIOUR-ASSERTION] Tests assert observable behaviour** — Unit tests and acceptance scenarios assert observable behaviour — returned values, errors and boundary collaborator calls — rather than private order, counters or internal state.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**/*.spec.ts`, `tests/acceptance/features/**/*.feature` · Src: [12], [13], project: docs/unit-tests.md, project: docs/acceptance-tests.md
- **[TEST-TIME-RANDOMNESS-ORDERING-CONTROL] Time, randomness and ordering are controlled** — Tests control time, randomness and ordering: no test depends on unseeded generated values, real wall-clock time or natural database ordering, and any mocked clock is restored.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.spec.ts`, `tests/shared/utils/faketories/**`, `tests/acceptance/support/fixtures/**` · Src: [13], [1], project: docs/unit-tests.md
- **[TEST-FOCUSED-SKIPPED-PLACEHOLDER-TEST-ABSENCE] No focused, skipped or placeholder tests are committed** — No committed unit spec or acceptance feature contains a focused, skipped, todo or empty test; a disabled test is removed or tracked by an issue.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/**/*.spec.ts`, `tests/acceptance/features/**/*.feature`, `configs/vitest/vitest.config.ts` · Src: [1], [4], project: docs/unit-tests.md

## 8. Test tooling hygiene

- **[TEST-TEST-SCRIPT-ALIAS-CONFIG-SYNC] Test scripts, aliases and configs stay in sync** — Every test command documented in the guides and CI exists in the workspace manifest, every test path alias is configured for each runner and compiler, and mutation and acceptance configurations target the documented source tree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `configs/vitest/vitest.config.ts`, `configs/stryker/stryker.config.mjs`, `configs/cucumber/**` · Src: [2], [7], project: docs/architecture.md §9, project: docs/unit-tests.md

## Sources

[1] JavaScript & Node.js testing best practices: https://github.com/goldbergyoni/javascript-testing-best-practices (fetched 2026-11-04)
[2] Coverage | Guide | Vitest: https://vitest.dev/guide/coverage.html (fetched 2026-11-04)
[3] coverage | Config | Vitest: https://vitest.dev/config/coverage (fetched 2026-11-04)
[4] Mocking | Guide | Vitest: https://vitest.dev/guide/mocking.html (fetched 2026-11-04)
[5] Configuration | StrykerJS: https://stryker-mutator.io/docs/stryker-js/configuration/ (fetched 2026-11-04)
[6] Incremental | StrykerJS: https://stryker-mutator.io/docs/stryker-js/incremental/ (fetched 2026-11-04)
[7] Vitest Runner | StrykerJS: https://stryker-mutator.io/docs/stryker-js/vitest-runner/ (fetched 2026-11-04)
[8] Writing better Gherkin | Cucumber: https://cucumber.io/docs/bdd/better-gherkin/ (fetched 2026-11-04)
[9] Anti-patterns | Cucumber: https://cucumber.io/docs/guides/anti-patterns/ (fetched 2026-11-04)
[10] Parallel execution | Cucumber: https://cucumber.io/docs/guides/parallel-execution/ (fetched 2026-11-04)
[11] Testing | NestJS: https://docs.nestjs.com/fundamentals/testing (fetched 2026-11-04)
[12] The Practical Test Pyramid: https://martinfowler.com/articles/practical-test-pyramid.html (fetched 2026-11-04)
[13] Eradicating Non-Determinism in Tests: https://martinfowler.com/articles/nonDeterminism.html (fetched 2026-11-04)
