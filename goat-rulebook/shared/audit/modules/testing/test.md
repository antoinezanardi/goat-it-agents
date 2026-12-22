# TEST — testing module

## Strategy and risk coverage

- **[TEST-LAYERED-STRATEGY-DOCUMENTED] Documented layered test strategy** — The testing guides state which risk each test layer covers, that the coverage gate is a floor and not proof of test effectiveness, and a dated register of every deliberately untested area with a tracking issue or accepted-risk note each.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [3], [4], project: @decision
- **[TEST-EVERY-ROUTE-SCENARIO] Every route has an acceptance scenario** — Every route or page exposed by the application is visited or requested by at least one acceptance scenario asserting its documented success status or page and response shape, or is excluded with a reason in the documented test conventions; a change adding or changing a route adds or updates its scenario.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [5], [20], project: @decision
- **[TEST-USER-BEHAVIOUR-SCENARIO] New observable behaviour has success and failure scenarios** — A change that adds or alters observable behaviour adds or updates an acceptance scenario in the feature of the matching domain, with a success scenario and at least one key failure scenario asserting the observable outcome.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [3], project: @decision
- **[TEST-BUG-FIX-REGRESSION] Bug fix carries a regression test** — Every bug-fix change also adds or modifies a unit spec or acceptance scenario that fails without the fix and whose title names the fixed condition, with any exception justified in the commit or pull request.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], [1], project: @decision
- **[TEST-UNHAPPY-PATHS-BOUNDARY] Unhappy paths tested per boundary** — For every flow depending on an external system, each documented failure mode (error, timeout, empty result, unavailability, rate limiting, invalid input) has at least one unit spec or acceptance scenario, and a change adding a failure branch adds the test for that branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], [1], project: @decision
- **[TEST-CONTRACT-CHANGE-SPECS] Contract changes update their specs** — A change to a data schema or a mapper updates the matching spec with a valid-payload case and a malformed-payload case covering the changed field.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [3], project: @decision
- **[TEST-CHANGED-BEHAVIOUR-SPEC] Changed behaviour updates its unit spec** — A change altering the behaviour of a covered production unit modifies that unit's own spec to assert the new behaviour, rather than relying on incidental coverage from other specs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4], project: @decision
- **[TEST-NO-UNIT-NETWORK] No unit test reaches the real network** — No unit spec performs a real network call: network access is stubbed by the documented test setup or injected per spec.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], [6], project: @decision

## Unit test quality

- **[TEST-UNIT-SUITE-SHARED-CONFIGURATION] Unit suite runs under one shared configuration** — The unit test runner is configured in one shared configuration with the shared setup active and includes only the documented unit specs, so bootstrap is not repeated per spec.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [7], project: @decision
- **[TEST-UNIT-TEST-SINGLE-ASSERTION] Unit tests carry one assertion each** — Each unit test case contains exactly one assertion, so a failure identifies the single violated expectation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision
- **[TEST-UNIT-TEST-NAME-CONVENTION] Unit test names follow the documented convention** — Every unit test name follows the documented behaviour-first naming contract and names no implementation step.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [3], project: @decision
- **[TEST-ASSERTION-GUARDS-ENFORCED] Assertion, focus and structure guards enforced** — The documented lint guards against assertion-free tests, focused or disabled tests, multiple expectations, invalid titles, conditional assertions and misplaced hoisted APIs are set to `error` in every unit-test lint configuration, so such tests cannot land.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], project: @decision
- **[TEST-NO-TAUTOLOGICAL-ASSERTIONS] No tautological or existence-only assertions** — No spec asserts a constant truth or uses an existence check as proof of behaviour, and value-returning units are asserted against the exact expected value, with no snapshots of rendered markup or serialized blobs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision
- **[TEST-ERROR-ASSERTIONS-SPECIFIC] Error assertions are specific** — Every error-path test asserts the error class, message or payload, never a bare rejection or throw check that any failure satisfies.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision
- **[TEST-OBSERVABLE-BEHAVIOUR-ASSERTION] Tests assert observable behaviour** — Unit tests and acceptance scenarios assert observable behaviour (returned values, errors and boundary collaborator calls) rather than private order, counters or internal state.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [8], project: @decision
- **[TEST-TIME-CONTROLLED-EXPLICITLY] Time is controlled explicitly** — Every unit run uses a fixed timezone, and every spec touching dates, timers or animation frames installs fake timers and restores real timers afterwards, so no assertion depends on the real clock.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [8], [3], [6], project: @decision
- **[TEST-FAKETORY-OUTCOMES-DETERMINISTIC] Test-data outcomes are deterministic** — Every field an assertion or branch depends on is passed explicitly through the test-data factory override or the random generator is seeded, so no test outcome depends on an unseeded random value.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [8], [3], project: @decision
- **[TEST-MOCK-ISOLATION-FLAGS] Mock isolation on every project** — Mock reset, clear and restore are enabled in the shared configuration inherited by every unit project, including projects running without test-file isolation, and every global or environment stub is unstubbed after each test unless the project unstubs automatically (verified: vitest 5.0).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [6], project: @decision
- **[TEST-ORDER-INDEPENDENT-STABLE] Specs and scenarios are order-independent and stable** — Unit specs pass under randomized order for every project and when run alone, and repeated acceptance runs on the same fresh build all pass with no intermittently failing scenario (verified: vitest 5.0).
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [8], [9], [10]
- **[TEST-ASYNC-ASSERTIONS-AWAITED] Async assertions are awaited** — The promise-handling lint guards apply to spec files, and every asynchronous assertion and helper call in a spec is awaited.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], [3]
- **[TEST-FOCUSED-SKIPPED-PLACEHOLDER-TEST-ABSENCE] No focused, skipped or placeholder tests are committed** — No committed unit spec or acceptance feature contains a focused, skipped, todo or empty test; a disabled test is removed or tracked by an issue.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], [6], project: @decision

## Coverage

- **[TEST-COVERAGE-INCLUDES-ALL-SOURCES] Coverage includes every production source** — The coverage configuration explicitly includes all production source files, so never-imported files cannot escape the threshold (verified: vitest 5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [12], [1], [13], project: @decision
- **[TEST-COVERAGE-ALL-METRICS-GATED] All coverage metrics gated at the documented floor** — The coverage thresholds gate statements, branches, functions and lines at the documented floor as an aggregate over all unit projects, with no lines-only substitute or per-file relaxation (verified: vitest 5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [12], [13], project: @decision
- **[TEST-COVERAGE-EXCLUSIONS-NARROW] Coverage exclusions are narrow and documented** — Every coverage exclusion covers only a documented class of non-executable file, the exclusion list is the single authoritative one, matches the documented test conventions exactly and excludes no file carrying executable logic.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], [13], project: @decision
- **[TEST-COVERAGE-SCOPE-SPEC-INVENTORY-MATCH] Coverage scope and spec inventory agree** — Every non-excluded production source file has a co-located unit spec, and exclusions are file-scoped rather than directory-wide.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], project: @decision
- **[TEST-COVERAGE-IGNORE-HINT-ABSENCE] No coverage ignore hints hide production code** — No production source file carries a coverage-ignore annotation; untestable declarations belong to a documented excluded file class.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], project: @decision

## Mocks and test data

- **[TEST-MOCK-ONLY-BOUNDARIES] Mock only at boundaries** — Mocks replace only the documented boundaries for each test level (collaborators, network, clock, storage, platform APIs); pure helpers and mappers run for real, and no spec mocks the module under test or its own helpers.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [6], [1], project: @decision
- **[TEST-MOCKS-TYPED-REAL-CONTRACTS] Mocks are typed against real contracts** — Shared mocks are typed against the real export and implement every member of the real contract, and mock payloads come from factories typed against domain types, so contract drift is a type error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [1], project: @decision
- **[TEST-SHARED-MOCK-FACTORY-CONTRACT] Shared mock factories follow the documented contract** — Every shared mock factory follows the documented factory contract for naming, arguments and override handling.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision
- **[TEST-TEST-DATA-FACTORY-CONTRACT] Test-data factories follow the documented contract** — Every test-data factory follows the documented factory signature, generates values, randomizes optional fields and exposes named exports only.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision
- **[TEST-TEST-DATA-FACTORY-SOURCE-MIRROR] Test-data factories mirror source organization** — Test-data factories mirror the documented source organization and path layout, and published-contract factories never mix with internal application factories.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision
- **[TEST-TEST-DATA-FACTORY-DOMAIN-CONSTANT-REUSE] Test-data factories reuse domain constants and helpers** — Test-data factories draw enumerated values and identifiers from exported domain constants and shared helpers, never hardcoding a value the domain constants already publish.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision
- **[TEST-INLINE-ADHOC-MOCK-DATA-LITERAL-ABSENCE] No ad-hoc mock or test-data literal is built inline** — Specs use the shared mock and test-data factories rather than inline collaborator stubs or domain object literals; a missing factory is added to the shared trees once.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision

## Acceptance quality and flakiness

- **[TEST-ACCEPTANCE-RUNNER-CONFIGURATION-MATCH] Acceptance runner matches the documented configuration** — The configured acceptance runner matches the documented feature, support, reporting and worker-profile contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], [15], project: @decision
- **[TEST-ACCEPTANCE-PRODUCTION-BUILD] Acceptance runs the production build** — Acceptance scenarios run, locally and in CI, against the production build served by the production server and never against a development server.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [15], [3], [5], project: @decision
- **[TEST-SANDBOX-FAILS-LOUDLY] Backing services are pinned containers and fail loudly** — Every backing service of the acceptance suite is a real containerized instance, never an in-memory substitute, pinned to an exact released version tag or digest, with a bounded health check independent of the failpoints the suite manipulates, awaited by CI before the suite runs and with its data removed at teardown or reset per run; a readiness failure aborts the run and a failing reset fails the scenario hook instead of being swallowed.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [15], [8], [19], project: @decision
- **[TEST-FRESH-STATE-PER-SCENARIO] Fresh state per scenario** — Every scenario starts with a reset data store and fresh client state (for a browser, a new context and page), and relies on no data, cookies, storage, ordering or state produced by another scenario or worker.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [8], [5], project: @decision
- **[TEST-ACCEPTANCE-WORLD-HOOK-RUN-ISOLATION] Acceptance world and hooks isolate each run** — The acceptance world owns per-run state, and lifecycle hooks start the application and its services before scenarios, reset per-scenario state, print failure diagnostics only on failure and tear everything down after all scenarios.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [15], project: @decision
- **[TEST-SHARED-STATE-KEYED-SCENARIO] Shared server state keyed per scenario** — Scenarios touching server state that the per-scenario reset does not clear use a client identifier unique across the whole suite, so parallel workers and any scenario order cannot interfere.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [11], [8], project: @decision
- **[TEST-DETERMINISTIC-FIXTURES] Deterministic fixtures** — Fixture sets use literal values, the default locale is pinned, and no test or scenario asserts on the current date or on unspecified ordering from a data store or upstream service.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [8], [3], [16], project: @decision
- **[TEST-NO-FIXED-SLEEPS] No fixed sleeps, justified timeouts** — No step, helper or hook waits on a fixed delay: every wait is driven by an assertion, load state, URL, state, event or condition, the default step timeout is the documented value, and every explicit timeout belongs to an inherently long operation listed in the documented test conventions.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [11], [8], project: @decision
- **[TEST-NO-RETRY-MASKING] No retry masking flakiness** — Neither the acceptance configuration nor any command or CI step retries a failed scenario; a scenario that passes only on retry is reported and counted as flaky, never as passed.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [15], [21], project: @decision
- **[TEST-ONE-BEHAVIOUR-SCENARIO] One behaviour per scenario** — Each scenario verifies one business behaviour within the documented step limit, distinct outcomes live in separate scenarios or an outline, and repeated action-outcome pairs only re-check the same behaviour across inputs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], [17], project: @decision
- **[TEST-NO-AMBIGUOUS-STEPS] No ambiguous or duplicate step definitions** — No two step definitions match the same Gherkin text, and a domain step is added only when no generic step covers the action.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], [17], project: @decision
- **[TEST-ACCEPTANCE-FAILURE-ARTIFACT-DIAGNOSABILITY] Acceptance failures are diagnosable from artifacts** — A failed acceptance scenario flushes application logs, records its request and response state and leaves the documented report artifacts, so the failure is diagnosable from run output alone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [15], project: @decision
- **[TEST-NEW-DOMAIN-ACCEPTANCE-INFRASTRUCTURE-UPDATE] New domains update acceptance infrastructure** — Adding a domain or persisted data set updates the documented acceptance infrastructure in the same change, and no acceptance helper references an unregistered one.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision

## Quality gates and hooks

- **[TEST-QUALITY-GATE-DOCUMENTED-ORDER] Quality gates run in the documented order for every code change** — Every code change runs the documented quality-gate sequence in order before completion, and a failure resumes the sequence from the failed gate without skipping any gate.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], project: @decision
- **[TEST-CONDITIONAL-DEFINITION-DONE-TASK-END] Conditional Definition of Done is evaluated at task end** — At the end of every task, each applicable item in the documented Definition of Done is evaluated and reported, with inapplicable items explicitly marked N/A.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision

## Test tooling hygiene

- **[TEST-TEST-SCRIPT-ALIAS-CONFIG-SYNC] Test commands and runner configs stay in sync** — Every test command documented in the guides and CI exists in the package manifest, every test path alias is configured for each runner and compiler, and every test runner configuration, mutation and acceptance configurations included, targets the documented source tree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], [18], project: @decision

## CI test infrastructure

- **[TEST-REPORTS-UPLOADED-ON-FAILURE] Test reports uploaded on failure** — CI uploads the coverage and acceptance reports even when the test run fails, so a red job is diagnosable from artifacts alone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11]
- **[TEST-FLAKY-QUARANTINE-POLICY] Flaky-test quarantine policy** — A documented quarantine mechanism excludes flaky tests from the blocking run only with a linked issue and a documented maximum age per quarantined test, and flaky tests are never silently deleted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], project: @decision

## Test-docs drift

- **[TEST-DOCS-MATCH-DISK] Documented test trees, tags and setup tables match disk** — The tag, feature-tree, step-definition and setup or mock tables in the testing guides list exactly the tags, domains, files and mock members that exist, and every feature carries its domain tag.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [5], project: @decision

## Sources

[1] The Practical Test Pyramid: https://martinfowler.com/articles/practical-test-pyramid.html (fetched 2026-11-04)
[2] Testing | Vue.js — https://vuejs.org/guide/scaling-up/testing.html — fetched 2026-10-31 (Vue 3 docs, undated)
[3] JavaScript & Node.js testing best practices: https://github.com/goldbergyoni/javascript-testing-best-practices (fetched 2026-11-04)
[4] What is mutation testing? | Stryker — https://stryker-mutator.io/docs/ — fetched 2026-10-31 (Stryker general docs)
[5] Testing | Nuxt — https://nuxt.com/docs/4.x/getting-started/testing — fetched 2026-10-31 (Nuxt 4.x, @nuxt/test-utils 4.3)
[6] Mocking | Guide | Vitest: https://vitest.dev/guide/mocking.html (fetched 2026-11-04)
[7] Testing | NestJS: https://docs.nestjs.com/fundamentals/testing (fetched 2026-11-04)
[8] Eradicating Non-Determinism in Tests: https://martinfowler.com/articles/nonDeterminism.html (fetched 2026-11-04)
[9] sequence | Config | Vitest — https://vitest.dev/config/sequence — fetched 2026-10-31 (vitest 5.0)
[10] Configuration | StrykerJS — https://stryker-mutator.io/docs/stryker-js/configuration/ — fetched 2026-10-31 (StrykerJS v7+ options)
[11] Best Practices | Playwright — https://playwright.dev/docs/best-practices — fetched 2026-10-31 (docs © 2026)
[12] Coverage | Guide | Vitest: https://vitest.dev/guide/coverage.html (fetched 2026-11-04)
[13] coverage | Config | Vitest: https://vitest.dev/config/coverage (fetched 2026-11-04)
[14] Writing better Gherkin | Cucumber: https://cucumber.io/docs/bdd/better-gherkin/ (fetched 2026-11-04)
[15] Parallel execution | Cucumber: https://cucumber.io/docs/guides/parallel-execution/ (fetched 2026-11-04)
[16] Emulation | Playwright — https://playwright.dev/docs/emulation — fetched 2026-10-31 (docs © 2026)
[17] Anti-patterns | Cucumber: https://cucumber.io/docs/guides/anti-patterns/ (fetched 2026-11-04)
[18] Vitest Runner | StrykerJS: https://stryker-mutator.io/docs/stryker-js/vitest-runner/ (fetched 2026-11-04)
[19] Docker Compose — Services top-level element (healthcheck) — https://docs.docker.com/reference/compose-file/services/ — fetched 2026-11-04 (Compose Specification)
[20] RFC 9110 — HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110.html (fetched 2026-11-04)
[21] Retries | Playwright — https://playwright.dev/docs/test-retries — fetched 2026-10-31 (docs © 2026)
