# TEST — Testing & quality assurance

Effectiveness and reliability of the Goat It web game test suites: the test strategy and risk coverage across the unit-test projects and the acceptance suite that runs against the built app and the Dockerized Goat It API sandbox; unit assertion quality, determinism and isolation; what the coverage gate does and does not prove, and mutation testing; mocking discipline at the framework boundaries; acceptance locators, waits, hydration, data isolation and flakiness; the browser, device, locale and timezone matrix; visual, load and security test types; the CI test infrastructure (reports, sandbox, environment parity, quarantine); drift between the testing guides and the suites. Per-file spec and step conventions are audited by the `/lint-unit-tests` and `/lint-acceptance-tests` commands, not here (the `unit-testing` and `acceptance-testing` skills define them).

The professional bar is a suite where every risk has a named layer, every bug fix and behaviour change carries a test, no test touches the real network or the real clock, acceptance scenarios are user-facing, auto-waiting and isolated, and coverage numbers are backed by assertion quality and mutation evidence. The legacy per-file convention sweep section was empty and is not carried over.

**Decision doc:** `docs/acceptance-testing.md` when the evidence is under `tests/acceptance/**` or concerns E2E, visual or load testing, else `docs/unit-testing.md` (section `## GOAT audit decisions` in the chosen doc).

**Not in this category:** CI pipeline hardening, quality-gate wiring, `continue-on-error` neutralization, required status checks, CodeQL/SAST → CICD · axe rule set, WCAG tags, scanned pages × states × viewports, axe exclusions, keyboard and focus criteria → A11Y · Lighthouse CI assertions and bundle-size budgets → PERF · security header, CSP, rate-limit and body-guard behaviour itself → SEC · dependency and secret scanning → SUP · runtime upstream DTO validation and degradation → REL · translation parity specs → I18N · spec placement, source/spec companions and Vitest routing by suffix → ARCH · general ESLint/Oxlint parity and TypeScript strictness → CODE · README/CONTRIBUTING invariants and generic docs drift → DOCS · per-file spec and step conventions → `/lint-unit-tests` and `/lint-acceptance-tests` (the audit does not duplicate them). **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Coverage meaning and mutation testing](#1-coverage-meaning-and-mutation-testing)
- [2. Mocking discipline](#2-mocking-discipline)
- [3. Acceptance quality and flakiness](#3-acceptance-quality-and-flakiness)
- [4. Browser and device matrix](#4-browser-and-device-matrix)
- [5. Accessibility, visual, load and security test types](#5-accessibility-visual-load-and-security-test-types)
- [6. Mocks and test data](#6-mocks-and-test-data)
- [Sources](#sources)

## 1. Coverage meaning and mutation testing

- **[TEST-MUTATION-CRITICAL-MODULES] Mutation testing on critical modules** — Mutation testing targets the documented critical modules with an explicit break threshold, lists production files only and triages survivors; otherwise the testing guide records the deferral.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `docs/unit-testing.md` · Src: [8], [9], project: docs/unit-testing.md

## 2. Mocking discipline

- **[TEST-MOCK-SETUP-PROJECT-SCOPE] Mock setup files load in the right projects** — Each mock setup file set loads only in the projects the documented test conventions assign it to, every mock file appears in its matching set, and no set entry points to a missing file.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `configs/vitest/vitest.config.projects.constants.ts`, `configs/vitest/vitest.config.setup-files.constants.ts` · Src: [5], [7], project: docs/unit-testing.md §2
- **[TEST-HOIST-SAFE-IMPORT-MOCKS] Hoist-safe framework import mocks** — Each spec mocks a given framework import at most once, varies behaviour between tests through hoisted values, and mock factories reference only hoisted values or imports, because the mock compiles to a hoisted module mock (verified: @nuxt/test-utils 4.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `**/*.spec.ts`, `tests/unit/setup/**` · Src: [7], [5]
- **[TEST-ACCEPTANCE-REAL-UPSTREAM] Acceptance exercises the real upstream path** — The acceptance suite reaches the Dockerized API sandbox through the application's server proxy, and route interception of proxy calls is limited to scenarios provoking a failure path, so contract drift hidden by unit stubs surfaces.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/**` · Src: [10], [1], project: docs/acceptance-testing.md §9

## 3. Acceptance quality and flakiness

- **[TEST-USER-FACING-LOCATORS] User-facing locators** — Steps and helpers locate elements by accessible role first, then test id, then text; implementation-coupled selectors appear only where no role or test id exists.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/helpers/**` · Src: [2], project: docs/acceptance-testing.md §7.2
- **[TEST-WEB-FIRST-ASSERTIONS] Web-first assertions** — UI assertions use auto-retrying locator assertions; none evaluates a one-shot visibility or text snapshot into a plain boolean comparison, except the results of documented helpers.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/helpers/**` · Src: [2], project: docs/acceptance-testing.md §7.3
- **[TEST-INTERACT-AFTER-HYDRATION] Interaction only after hydration** — Every navigation followed by an interaction waits for page load and completed hydration, except the documented offline-navigation step, since interacting before hydration is a documented flake source (verified: @nuxt/test-utils 4.3).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/**`, `tests/acceptance/features/support/helpers/**` · Src: [7], project: docs/acceptance-testing.md §12
- **[TEST-FAILURE-DIAGNOSTICS-CAPTURED] Failure diagnostics captured** — Every failed scenario attaches a screenshot to the report and saves a trace retained only for failures, so a CI failure is diagnosable without a rerun.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/hooks.ts`, `tests/acceptance/features/support/helpers/**` · Src: [2]

## 4. Browser and device matrix

- **[TEST-BROWSER-MATRIX-DECISION] Browser and device matrix is an explicit decision** — The documented browser matrix is either run for the critical game flow, or the testing guide records the reduced matrix as an accepted risk naming what is not covered, and the documented critical scenarios also run in a real mobile device context with touch, not only a resized viewport (verified: @nuxt/test-utils 4.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/hooks.ts`, `docs/acceptance-testing.md` · Src: [2], [6], [7], project: docs/acceptance-testing.md
- **[TEST-LOCALE-TIMEZONE-EXPLICIT] Browser locale and timezone set explicitly** — Every browser context sets its locale and timezone explicitly instead of inheriting the host, and the critical flow is covered in every documented locale (verified: playwright 1.64).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/support/hooks.ts`, `tests/acceptance/features/**/*.feature` · Src: [14], [11], project: docs/i18n.md
- **[TEST-OFFLINE-REDUCED-MOTION-COVERED] Offline and reduced-motion emulation covered** — Offline scenarios switch the context offline and assert the offline UI, and at least one scenario emulates reduced motion before asserting the page (verified: playwright 1.64).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/pwa/**`, `tests/acceptance/features/step-definitions/accessibility/**` · Src: [14], [4], project: docs/acceptance-testing.md §7.5

## 5. Accessibility, visual, load and security test types

- **[TEST-VISUAL-REGRESSION-DECISION] Visual regression is an explicit decision** — Either screenshot baselines generated on the CI platform are committed for the documented key pages with animations disabled, or the testing guide records the skip rationale and compensating checks.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/acceptance-testing.md`, `tests/acceptance/features/**/*.ts` · Src: [3], project: docs/acceptance-testing.md
- **[TEST-LOAD-TESTING-DECISION] Load testing is an explicit decision** — Either a load smoke test runs minimal virtual users against the built app and its API proxy with thresholds on failure rate and tail latency, or the testing guide records the absence of load testing with the expected load profile.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/acceptance-testing.md`, `package.json` · Src: [12], project: docs/acceptance-testing.md
- **[TEST-SECURITY-BEHAVIOUR-ASSERTED] Security headers, CSP and abuse guards asserted** — Acceptance scenarios assert the documented security headers on an HTML route and on a proxy response, the content security policy with response-nonce inline scripts and no violation on the HTML route, and the documented abuse guards (rate-limit rejection with retry hint and per-client isolation, oversized-body and wrong-media-type rejection).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/security/**`, `tests/acceptance/features/step-definitions/security/**` · Src: [13], project: docs/security.md
- **[TEST-DAST-BASELINE-WIRED] DAST baseline wired or deferred** — A passive baseline scan runs against the built app at least per release with a rules file promoting relevant alerts to failures, since every alert defaults to a warning; otherwise the deferral is documented with an expiry date.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/build.yml`, `docs/acceptance-testing.md` · Src: [13], project: docs/acceptance-testing.md
- **[TEST-VISUAL-BASELINES-ENFORCED] Visual baselines enforced in CI** — Screenshot baselines for the documented key pages are generated on the CI platform, committed and compared on every acceptance run with animations disabled.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `tests/acceptance/features/**/*.ts`, `.github/actions/acceptance-tests/action.yml` · Src: [3], project: docs/acceptance-testing.md
- **[TEST-LOAD-SMOKE-ENFORCED] Load smoke test enforced in CI** — A load smoke test runs in CI against the built app with thresholds on failure rate and tail latency that fail the run when exceeded.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `package.json`, `.github/workflows/build.yml` · Src: [12], project: docs/acceptance-testing.md

## 6. Mocks and test data

- **[TEST-LEVEL-MOCK-BOUNDARIES] Each test level mocks only its documented boundary** — Mocks target only the documented boundaries (repositories, network, clock, storage, browser APIs, framework auto-imports and the globally mocked composables).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `**/*.spec.ts`, `tests/unit/setup/**` · Src: [5], [10], project: docs/unit-testing.md

## Sources

[1] JavaScript & Node.js testing best practices — https://github.com/goldbergyoni/javascript-testing-best-practices — fetched 2026-10-31 (readme August 2025)
[2] Best Practices | Playwright — https://playwright.dev/docs/best-practices — fetched 2026-10-31 (docs © 2026)
[3] Visual comparisons | Playwright — https://playwright.dev/docs/test-snapshots — fetched 2026-10-31 (docs © 2026)
[4] Accessibility testing | Playwright — https://playwright.dev/docs/accessibility-testing — fetched 2026-10-31 (docs © 2026)
[5] Mocking | Vitest — https://vitest.dev/guide/mocking.html — fetched 2026-10-31 (vitest 5.0)
[6] Testing | Vue.js — https://vuejs.org/guide/scaling-up/testing.html — fetched 2026-10-31 (Vue 3 docs, undated)
[7] Testing | Nuxt — https://nuxt.com/docs/4.x/getting-started/testing — fetched 2026-10-31 (Nuxt 4.x, @nuxt/test-utils 4.3)
[8] What is mutation testing? | Stryker — https://stryker-mutator.io/docs/ — fetched 2026-10-31 (Stryker general docs)
[9] Configuration | StrykerJS — https://stryker-mutator.io/docs/stryker-js/configuration/ — fetched 2026-10-31 (StrykerJS v7+ options)
[10] The Practical Test Pyramid — https://martinfowler.com/articles/practical-test-pyramid.html — fetched 2026-10-31 (26 Feb 2018)
[11] Eradicating Non-Determinism in Tests — https://martinfowler.com/articles/nonDeterminism.html — fetched 2026-10-31 (14 Apr 2011)
[12] Load test types | Grafana k6 — https://grafana.com/docs/k6/latest/testing-guides/test-types/ — fetched 2026-10-31 (latest)
[13] ZAP Baseline Scan — https://www.zaproxy.org/docs/docker/baseline-scan/ — fetched 2026-10-31 (© 2026 ZAP dev team)
[14] Emulation | Playwright — https://playwright.dev/docs/emulation — fetched 2026-10-31 (docs © 2026)
