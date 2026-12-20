# TEST — Testing & quality assurance

Effectiveness and reliability of the Goat It web game test suites: the test strategy and risk coverage across the unit-test projects and the acceptance suite that runs against the built app and the Dockerized Goat It API sandbox; unit assertion quality, determinism and isolation; what the coverage gate does and does not prove, and mutation testing; mocking discipline at the framework boundaries; acceptance locators, waits, hydration, data isolation and flakiness; the browser, device, locale and timezone matrix; visual, load and security test types; the CI test infrastructure (reports, sandbox, environment parity, quarantine); drift between the testing guides and the suites. Per-file spec and step conventions are audited by the `/lint-unit-tests` and `/lint-acceptance-tests` commands, not here (the `unit-testing` and `acceptance-testing` skills define them).

The professional bar is a suite where every risk has a named layer, every bug fix and behaviour change carries a test, no test touches the real network or the real clock, acceptance scenarios are user-facing, auto-waiting and isolated, and coverage numbers are backed by assertion quality and mutation evidence. Platinum aims (section 10) add enforced mutation, visual and load targets beyond conformance; they never count toward the conformance grade. The legacy per-file convention sweep section was empty and is not carried over.

**Decision doc:** `docs/acceptance-testing.md` when the evidence is under `tests/acceptance/**` or concerns E2E, visual or load testing, else `docs/unit-testing.md` (section `## GOAT audit decisions` in the chosen doc).

**Not in this category:** CI pipeline hardening, quality-gate wiring, `continue-on-error` neutralization, required status checks, CodeQL/SAST → CICD · axe rule set, WCAG tags, scanned pages × states × viewports, axe exclusions, keyboard and focus criteria → A11Y · Lighthouse CI assertions and bundle-size budgets → PERF · security header, CSP, rate-limit and body-guard behaviour itself → SEC · dependency and secret scanning → SUP · runtime upstream DTO validation and degradation → REL · translation parity specs → I18N · spec placement, source/spec companions and Vitest routing by suffix → ARCH · general ESLint/Oxlint parity and TypeScript strictness → CODE · README/CONTRIBUTING invariants and generic docs drift → DOCS · per-file spec and step conventions → `/lint-unit-tests` and `/lint-acceptance-tests` (the audit does not duplicate them). **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Strategy and risk coverage](#1-strategy-and-risk-coverage)
- [2. Unit test quality](#2-unit-test-quality)
- [3. Coverage meaning and mutation testing](#3-coverage-meaning-and-mutation-testing)
- [4. Mocking discipline](#4-mocking-discipline)
- [5. Acceptance quality and flakiness](#5-acceptance-quality-and-flakiness)
- [6. Browser and device matrix](#6-browser-and-device-matrix)
- [7. Accessibility, visual, load and security test types](#7-accessibility-visual-load-and-security-test-types)
- [8. CI test infrastructure](#8-ci-test-infrastructure)
- [9. Test-docs drift](#9-test-docs-drift)
- [10. Platinum aims](#10-platinum-aims)
- [Sources](#sources)

## 1. Strategy and risk coverage

- **[TEST-LAYERED-STRATEGY-DOCUMENTED] Documented layered test strategy** — The testing guides state which risk each test layer covers, that the coverage gate is a floor and not proof of test effectiveness, and a dated register of every deliberately untested area with a tracking issue or accepted-risk note each.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/unit-testing.md`, `docs/acceptance-testing.md` · Src: [14], [10], [1], [12], project: docs/architecture.md §8
- **[TEST-EVERY-ROUTE-SCENARIO] Every route has an acceptance scenario** — Every page and every root server route is visited or requested by at least one acceptance scenario, or is excluded with a reason in the documented test conventions; a change adding a page or root route adds its scenario.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/pages/**/*.vue`, `server/routes/**`, `tests/acceptance/features/**/*.feature` · Src: [10], [11], project: docs/acceptance-testing.md
- **[TEST-USER-BEHAVIOUR-SCENARIO] New user-facing behaviour has a scenario** — A change that adds or alters user-visible behaviour adds or updates an acceptance scenario, in the feature of the matching domain, that asserts the visible outcome.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/**/*.feature`, `app/**/*.vue` · Src: [14], [1], project: docs/acceptance-testing.md §10
- **[TEST-BUG-FIX-REGRESSION] Bug fix carries a regression test** — Every bug-fix change that touches production code also adds or modifies a unit spec or acceptance scenario that fails without the fix and whose title names the fixed condition, with any exception justified in the commit or pull request.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `**/*.spec.ts`, `tests/acceptance/features/**/*.feature` · Src: [14], [1], project: docs/unit-testing.md
- **[TEST-UNHAPPY-PATHS-BOUNDARY] Unhappy paths tested per boundary** — For every upstream-dependent flow, each documented failure mode (upstream error, timeout, empty result, offline, rate limiting, invalid input) has at least one unit spec or acceptance scenario, and a change adding a failure branch adds the test for that branch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/**`, `app/repositories/**`, `app/stores/**`, `tests/acceptance/features/**/*.feature` · Src: [1], [14], project: docs/unit-testing.md
- **[TEST-CONTRACT-CHANGE-SPECS] Contract changes update their specs** — A change to a data schema or a mapper updates the matching spec with a valid-payload case and a malformed-payload case covering the changed field.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/schemas/**`, `server/utils/goat-it-api/mappers/**` · Src: [14], [1], project: docs/unit-testing.md §6.10
- **[TEST-NO-UNIT-NETWORK] No unit test reaches the real network** — No unit spec performs a real HTTP call: network access is stubbed by the documented test setup or injected per spec.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `**/*.spec.ts`, `tests/unit/setup/**` · Src: [1], [5], project: docs/unit-testing.md §4

## 2. Unit test quality

- **[TEST-ASSERTION-GUARDS-ENFORCED] Assertion, focus and structure guards enforced** — The documented lint guards against assertion-free tests, focused or disabled tests, multiple expectations, invalid titles, conditional assertions and misplaced hoisted APIs are set to `error` in every unit-test lint configuration, so such tests cannot land.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/eslint/flat-configs/eslint-unit-tests.config.ts`, `oxlint.config.jsonc` · Src: [1], project: docs/unit-testing.md §10
- **[TEST-NO-TAUTOLOGICAL-ASSERTIONS] No tautological or existence-only assertions** — No spec asserts a constant truth or uses an existence check as proof of behaviour, and value-returning units are asserted against the exact expected value, with no snapshots of rendered HTML or JSON blobs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `**/*.spec.ts` · Src: [1], project: docs/unit-testing.md §10
- **[TEST-ERROR-ASSERTIONS-SPECIFIC] Error assertions are specific** — Every error-path test asserts the error class, message or payload, never a bare rejection or throw check that any failure satisfies.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `**/*.spec.ts` · Src: [1], project: docs/unit-testing.md §10
- **[TEST-TIME-CONTROLLED-EXPLICITLY] Time is controlled explicitly** — Every unit project runs in a fixed timezone, and every spec touching dates, timers or animation frames installs fake timers and restores real timers afterwards, so no assertion depends on the real clock.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/vitest/vitest.config.constants.ts`, `**/*.spec.ts` · Src: [15], [5], project: docs/unit-testing.md §4
- **[TEST-FAKETORY-OUTCOMES-DETERMINISTIC] Test-data outcomes are deterministic** — Every field an assertion or branch depends on is passed explicitly through the test-data factory override or the random generator is seeded, so no test outcome depends on an unseeded random value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/unit/utils/faketories/**`, `**/*.spec.ts` · Src: [1], [15], project: docs/unit-testing.md §9
- **[TEST-MOCK-ISOLATION-FLAGS] Mock isolation on every project** — Mock reset, clear and restore are enabled in the shared configuration inherited by every unit project, including projects running without test-file isolation, and every global or environment stub is unstubbed after each test unless the project unstubs automatically (verified: vitest 5.0).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/vitest/vitest.config.constants.ts`, `configs/vitest/vitest.config.projects.constants.ts` · Src: [5], project: AGENTS.md
- **[TEST-ORDER-INDEPENDENT-STABLE] Specs and scenarios are order-independent and stable** — Unit specs pass under randomized order for every project and when run alone, and repeated acceptance runs on the same fresh build all pass with no intermittently failing scenario (verified: vitest 5.0).
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [15], [9], [13]
- **[TEST-ASYNC-ASSERTIONS-AWAITED] Async assertions are awaited** — The promise-handling lint guards apply to spec files, and every asynchronous assertion and helper call in a spec is awaited.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/flat-configs/eslint-unit-tests.config.ts`, `oxlint.config.jsonc` · Src: [2], [1]

## 3. Coverage meaning and mutation testing

- **[TEST-COVERAGE-INCLUDES-ALL-SOURCES] Coverage includes every production source** — The coverage configuration explicitly includes all production source files, so never-imported files cannot escape the threshold (verified: vitest 5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/vitest/vitest.config.ts` · Src: [6], [7]
- **[TEST-COVERAGE-ALL-METRICS-GATED] All coverage metrics gated at the documented floor** — The coverage thresholds gate statements, branches, functions and lines at the documented floor as an aggregate across projects, not a lines-only threshold (verified: vitest 5.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `configs/vitest/vitest.config.ts` · Src: [6], [7], project: docs/unit-testing.md §3
- **[TEST-COVERAGE-EXCLUSIONS-NARROW] Coverage exclusions are narrow and documented** — Every coverage exclusion covers only a documented class of non-logic file, the exclusion list matches the documented test conventions exactly, and no production file carries a coverage-ignore hint.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/vitest/vitest.config.ts`, `docs/unit-testing.md`, `AGENTS.md` · Src: [6], project: docs/unit-testing.md §3
- **[TEST-CHANGED-BEHAVIOUR-SPEC] Changed behaviour updates its unit spec** — A change altering the behaviour of a covered production unit modifies that unit's own spec to assert the new behaviour, rather than relying on incidental coverage from other specs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `**/*.spec.ts` · Src: [1], [12], project: docs/unit-testing.md §6.12
- **[TEST-MUTATION-CRITICAL-MODULES] Mutation testing on critical modules** — Mutation testing targets the documented critical modules with an explicit break threshold, lists production files only and triages survivors; otherwise the testing guide records the deferral.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `docs/unit-testing.md` · Src: [12], [13], project: docs/unit-testing.md

## 4. Mocking discipline

- **[TEST-MOCK-ONLY-BOUNDARIES] Mock only at boundaries** — Mocks target only the documented boundaries (repositories, network, clock, storage, browser APIs, framework auto-imports and the globally mocked composables); pure helpers and mappers run for real, and no spec mocks the module under test or its own pure helpers.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `**/*.spec.ts`, `tests/unit/setup/**` · Src: [5], [14], project: docs/unit-testing.md
- **[TEST-MOCK-SETUP-PROJECT-SCOPE] Mock setup files load in the right projects** — Each mock setup file set loads only in the projects the documented test conventions assign it to, every mock file appears in its matching set, and no set entry points to a missing file.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/vitest/vitest.config.projects.constants.ts`, `configs/vitest/vitest.config.setup-files.constants.ts` · Src: [5], [11], project: docs/unit-testing.md §2
- **[TEST-MOCKS-TYPED-REAL-CONTRACTS] Mocks typed against real contracts** — Composable and repository mocks are typed against the real export and implement every method of the real contract, and mock payloads come from faketories typed against domain types, so contract drift is a type error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/unit/utils/mocks/**`, `tests/unit/utils/faketories/**` · Src: [14], project: docs/unit-testing.md §8
- **[TEST-HOIST-SAFE-IMPORT-MOCKS] Hoist-safe framework import mocks** — Each spec mocks a given framework import at most once, varies behaviour between tests through hoisted values, and mock factories reference only hoisted values or imports, because the mock compiles to a hoisted module mock (verified: @nuxt/test-utils 4.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `**/*.spec.ts`, `tests/unit/setup/**` · Src: [11], [5]
- **[TEST-ACCEPTANCE-REAL-UPSTREAM] Acceptance exercises the real upstream path** — The acceptance suite reaches the Dockerized API sandbox through the application's server proxy, and route interception of proxy calls is limited to scenarios provoking a failure path, so contract drift hidden by unit stubs surfaces.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/**` · Src: [14], [1], project: docs/acceptance-testing.md §9

## 5. Acceptance quality and flakiness

- **[TEST-USER-FACING-LOCATORS] User-facing locators** — Steps and helpers locate elements by accessible role first, then test id, then text; implementation-coupled selectors appear only where no role or test id exists.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/helpers/**` · Src: [2], project: docs/acceptance-testing.md §7.2
- **[TEST-WEB-FIRST-ASSERTIONS] Web-first assertions** — UI assertions use auto-retrying locator assertions; none evaluates a one-shot visibility or text snapshot into a plain boolean comparison, except the results of documented helpers.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/helpers/**` · Src: [2], project: docs/acceptance-testing.md §7.3
- **[TEST-NO-FIXED-SLEEPS] No fixed sleeps, justified timeouts** — No step, helper or hook waits on a fixed delay: every wait is driven by an assertion, load state, URL, event or condition, the default step timeout is the documented value, and every explicit timeout belongs to an inherently long operation listed in the documented test conventions.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/**/*.ts` · Src: [2], [15], project: docs/acceptance-testing.md §7.4
- **[TEST-INTERACT-AFTER-HYDRATION] Interaction only after hydration** — Every navigation followed by an interaction waits for page load and completed hydration, except the documented offline-navigation step, since interacting before hydration is a documented flake source (verified: @nuxt/test-utils 4.3).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/helpers/**` · Src: [11], project: docs/acceptance-testing.md §12
- **[TEST-FRESH-STATE-PER-SCENARIO] Fresh state per scenario** — Every scenario starts with a reset sandbox database and a new browser context and page, and no scenario relies on data, cookies or storage produced by another scenario.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/support/hooks.ts`, `tests/acceptance/features/support/fixtures/**` · Src: [15], [11], project: docs/acceptance-testing.md §9
- **[TEST-SHARED-STATE-KEYED-SCENARIO] Shared server state keyed per scenario** — Scenarios touching server state that the database reset does not clear use a client identifier unique across the whole suite, so parallel workers and any scenario order cannot interfere.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/security/**`, `tests/acceptance/features/step-definitions/security/**` · Src: [2], [15], project: docs/security.md
- **[TEST-DETERMINISTIC-FIXTURES] Deterministic fixtures** — Fixture sets use literal values, the default locale is pinned, and no scenario asserts on the current date or on random upstream ordering.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/support/fixtures/**`, `tests/acceptance/features/support/**` · Src: [15], [21]
- **[TEST-NO-RETRY-MASKING] No retry masking flakiness** — Neither the acceptance runner configuration nor the CI command retries failed scenarios silently; any enabled retry reports scenarios that pass only on retry as flaky and counts them, not as passed.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/cucumber/cucumber.json`, `.github/actions/acceptance-tests/action.yml` · Src: [20]
- **[TEST-ONE-BEHAVIOUR-SCENARIO] One behaviour per scenario** — Each scenario verifies one business behaviour within the documented step limit, distinct outcomes live in separate scenarios or an outline, and repeated action–outcome pairs only re-check the same behaviour across inputs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**/*.feature` · Src: [16], [17], project: docs/acceptance-testing.md
- **[TEST-NO-AMBIGUOUS-STEPS] No ambiguous or duplicate step definitions** — No two step definitions match the same Gherkin text, and a domain step is added only when no generic step covers the action.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/step-definitions/**/*-steps.ts` · Src: [17], project: docs/acceptance-testing.md §6.1
- **[TEST-FAILURE-DIAGNOSTICS-CAPTURED] Failure diagnostics captured** — Every failed scenario attaches a screenshot to the report and saves a trace retained only for failures, so a CI failure is diagnosable without a rerun.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/hooks.ts`, `tests/acceptance/features/support/helpers/**` · Src: [2]

## 6. Browser and device matrix

- **[TEST-BROWSER-MATRIX-DECISION] Browser and device matrix is an explicit decision** — The documented browser matrix is either run for the critical game flow, or the testing guide records the reduced matrix as an accepted risk naming what is not covered, and the documented critical scenarios also run in a real mobile device context with touch, not only a resized viewport (verified: @nuxt/test-utils 4.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/hooks.ts`, `docs/acceptance-testing.md` · Src: [2], [10], [11], project: docs/acceptance-testing.md
- **[TEST-LOCALE-TIMEZONE-EXPLICIT] Browser locale and timezone set explicitly** — Every browser context sets its locale and timezone explicitly instead of inheriting the host, and the critical flow is covered in every documented locale (verified: playwright 1.64).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/hooks.ts`, `tests/acceptance/features/**/*.feature` · Src: [21], [15], project: docs/i18n.md
- **[TEST-OFFLINE-REDUCED-MOTION-COVERED] Offline and reduced-motion emulation covered** — Offline scenarios switch the context offline and assert the offline UI, and at least one scenario emulates reduced motion before asserting the page (verified: playwright 1.64).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/pwa/**`, `tests/acceptance/features/step-definitions/accessibility/**` · Src: [21], [4], project: docs/acceptance-testing.md §7.5

## 7. Accessibility, visual, load and security test types

- **[TEST-VISUAL-REGRESSION-DECISION] Visual regression is an explicit decision** — Either screenshot baselines generated on the CI platform are committed for the documented key pages with animations disabled, or the testing guide records the skip rationale and compensating checks.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/acceptance-testing.md`, `tests/acceptance/features/**/*.ts` · Src: [3], project: docs/acceptance-testing.md
- **[TEST-LOAD-TESTING-DECISION] Load testing is an explicit decision** — Either a load smoke test runs minimal virtual users against the built app and its API proxy with thresholds on failure rate and tail latency, or the testing guide records the absence of load testing with the expected load profile.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/acceptance-testing.md`, `package.json` · Src: [18], project: docs/acceptance-testing.md
- **[TEST-SECURITY-BEHAVIOUR-ASSERTED] Security headers, CSP and abuse guards asserted** — Acceptance scenarios assert the documented security headers on an HTML route and on a proxy response, the content security policy with response-nonce inline scripts and no violation on the HTML route, and the documented abuse guards (rate-limit rejection with retry hint and per-client isolation, oversized-body and wrong-media-type rejection).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/security/**`, `tests/acceptance/features/step-definitions/security/**` · Src: [19], project: docs/security.md
- **[TEST-DAST-BASELINE-WIRED] DAST baseline wired or deferred** — A passive baseline scan runs against the built app at least per release with a rules file promoting relevant alerts to failures, since every alert defaults to a warning; otherwise the deferral is documented with an expiry date.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/build.yml`, `docs/acceptance-testing.md` · Src: [19], project: docs/acceptance-testing.md

## 8. CI test infrastructure

- **[TEST-REPORTS-UPLOADED-ON-FAILURE] Test reports uploaded on failure** — The unit and acceptance CI actions upload coverage and acceptance reports (structured results and failure screenshots) even when the run fails, so a red job is diagnosable from artifacts alone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/unit-tests/action.yml`, `.github/actions/acceptance-tests/action.yml` · Src: [2]
- **[TEST-SANDBOX-FAILS-LOUDLY] Sandbox readiness, reset and image pinning fail loudly** — Sandbox readiness failure aborts the run, a failing sandbox reset fails the scenario hook instead of being swallowed, and the sandbox images are pinned to a released version or digest rather than a moving tag, so an upstream change cannot redden unrelated pull requests.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/support/hooks.ts`, `tests/acceptance/features/support/helpers/**` · Src: [15], project: docs/acceptance-testing.md §9.3
- **[TEST-ACCEPTANCE-PRODUCTION-BUILD] Acceptance runs the production build** — CI runs acceptance scenarios against the production build served by the production server and never against a development server.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/support/hooks.ts`, `package.json`, `.github/actions/acceptance-tests/action.yml` · Src: [1], [11]
- **[TEST-FLAKY-QUARANTINE-POLICY] Flaky-test quarantine policy** — A documented quarantine mechanism excludes flaky tests from the blocking run only with a linked issue and a documented maximum age per quarantined test, and flaky tests are never silently deleted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/acceptance-testing.md`, `docs/unit-testing.md` · Src: [15], project: docs/acceptance-testing.md

## 9. Test-docs drift

- **[TEST-DOCS-MATCH-DISK] Documented test trees, tags and setup tables match disk** — The tag, feature-tree, step-definition and setup/mock tables in the testing guides list exactly the tags, domains, files and mock methods that exist, and every feature carries its domain tag.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/acceptance-testing.md`, `tests/acceptance/features/**/*.feature` · Src: [11], project: docs/acceptance-testing.md §5.2

## 10. Platinum aims

- **[TEST-MUTATION-SCORE-ENFORCED] Mutation score enforced in CI** — Mutation testing runs in CI on the documented critical modules and fails the run when the score drops below the documented break threshold.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `package.json`, `.github/workflows/build.yml` · Src: [12], [13], project: docs/unit-testing.md
- **[TEST-VISUAL-BASELINES-ENFORCED] Visual baselines enforced in CI** — Screenshot baselines for the documented key pages are generated on the CI platform, committed and compared on every acceptance run with animations disabled.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `tests/acceptance/features/**/*.ts`, `.github/actions/acceptance-tests/action.yml` · Src: [3], project: docs/acceptance-testing.md
- **[TEST-LOAD-SMOKE-ENFORCED] Load smoke test enforced in CI** — A load smoke test runs in CI against the built app with thresholds on failure rate and tail latency that fail the run when exceeded.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `package.json`, `.github/workflows/build.yml` · Src: [18], project: docs/acceptance-testing.md

## Sources

[1] JavaScript & Node.js testing best practices — https://github.com/goldbergyoni/javascript-testing-best-practices — fetched 2026-10-31 (readme August 2025)
[2] Best Practices | Playwright — https://playwright.dev/docs/best-practices — fetched 2026-10-31 (docs © 2026)
[3] Visual comparisons | Playwright — https://playwright.dev/docs/test-snapshots — fetched 2026-10-31 (docs © 2026)
[4] Accessibility testing | Playwright — https://playwright.dev/docs/accessibility-testing — fetched 2026-10-31 (docs © 2026)
[5] Mocking | Vitest — https://vitest.dev/guide/mocking.html — fetched 2026-10-31 (vitest 5.0)
[6] Coverage | Vitest — https://vitest.dev/guide/coverage.html — fetched 2026-10-31 (vitest 5.0)
[7] coverage | Config | Vitest — https://vitest.dev/config/coverage — fetched 2026-10-31 (vitest 5.0)
[9] sequence | Config | Vitest — https://vitest.dev/config/sequence — fetched 2026-10-31 (vitest 5.0)
[10] Testing | Vue.js — https://vuejs.org/guide/scaling-up/testing.html — fetched 2026-10-31 (Vue 3 docs, undated)
[11] Testing | Nuxt — https://nuxt.com/docs/4.x/getting-started/testing — fetched 2026-10-31 (Nuxt 4.x, @nuxt/test-utils 4.3)
[12] What is mutation testing? | Stryker — https://stryker-mutator.io/docs/ — fetched 2026-10-31 (Stryker general docs)
[13] Configuration | StrykerJS — https://stryker-mutator.io/docs/stryker-js/configuration/ — fetched 2026-10-31 (StrykerJS v7+ options)
[14] The Practical Test Pyramid — https://martinfowler.com/articles/practical-test-pyramid.html — fetched 2026-10-31 (26 Feb 2018)
[15] Eradicating Non-Determinism in Tests — https://martinfowler.com/articles/nonDeterminism.html — fetched 2026-10-31 (14 Apr 2011)
[16] Writing better Gherkin | Cucumber — https://cucumber.io/docs/bdd/better-gherkin/ — fetched 2026-10-31 (last updated 27 Oct 2026)
[17] Anti-patterns | Cucumber — https://cucumber.io/docs/guides/anti-patterns/ — fetched 2026-10-31 (last updated 27 Oct 2026)
[18] Load test types | Grafana k6 — https://grafana.com/docs/k6/latest/testing-guides/test-types/ — fetched 2026-10-31 (latest)
[19] ZAP Baseline Scan — https://www.zaproxy.org/docs/docker/baseline-scan/ — fetched 2026-10-31 (© 2026 ZAP dev team)
[20] Retries | Playwright — https://playwright.dev/docs/test-retries — fetched 2026-10-31 (docs © 2026)
[21] Emulation | Playwright — https://playwright.dev/docs/emulation — fetched 2026-10-31 (docs © 2026)
