## Pack overview (goat-it-web-game)

This pack audits the Goat It web game, a public Nuxt PWA that talks to the Goat It API through a server-side proxy. It has 20 categories and 1,083 checks (13 critical, 379 high, 573 medium, 116 low, 2 info). 207 checks carry `Core: ✓`, about 19.11 % of the checks, within the migration tolerance of the Goat Audit authoring standard. The manifest `description` holds the same totals.

## Category index (goat-it-web-game)

Diff triggers live in `manifest.json`. A changed decision doc triggers every category mapped to it.

| Code | Category | Reference | Decision doc | Notes |
|------|----------|-----------|--------------|-------|
| SEC | Application security | `references/sec-application-security.md` | `docs/security.md` | |
| SUP | Supply chain & dependencies | `references/sup-supply-chain.md` | `docs/security.md` | |
| CICD | CI/CD, release & repository governance | `references/cicd-ci-cd-release.md` | `docs/ci-cd.md` | Doc to create — issue #840 |
| PLAT | Runtime platform (containers, config, deployment) | `references/plat-runtime-platform.md` | `docs/operations.md` | |
| OPS | Observability & operations | `references/ops-observability-operations.md` | `docs/operations.md` | |
| REL | Reliability & resilience | `references/rel-reliability-resilience.md` | `docs/operations.md` | |
| LOGIC | Domain logic & data correctness | `references/logic-domain-logic.md` | `docs/game-logic.md` | Doc to create — issue #840 |
| PERF | Performance | `references/perf-performance.md` | `docs/performance.md` | Doc to create — issue #840 |
| A11Y | Accessibility | `references/a11y-accessibility.md` | `docs/accessibility.md` | Doc to create — issue #840 |
| I18N | Internationalization & localization | `references/i18n-internationalization.md` | `docs/i18n.md` | Doc to create — issue #840 |
| SEO | SEO & social sharing | `references/seo-seo-social.md` | `docs/seo.md` | |
| PWA | PWA, offline & browser compatibility | `references/pwa-pwa-offline-compatibility.md` | `docs/pwa.md` | |
| UX | UX & interaction quality | `references/ux-ux-interaction.md` | `docs/ux.md` | Doc to create — issue #840 |
| ARCH | Architecture & design | `references/arch-architecture.md` | `docs/architecture.md` | Also triggers on any changed import statement |
| STACK | Framework & stack correctness | `references/stack-framework-stack.md` | `docs/architecture.md` | |
| CODE | Code quality & conventions | `references/code-code-quality.md` | `docs/architecture.md` | |
| TEST | Testing & quality assurance | `references/test-testing-qa.md` | conditional, see below | Also triggers on any change adding or altering user-facing behaviour (strategy checks) |
| PRIV | Privacy, compliance & legal | `references/priv-privacy-compliance.md` | `docs/privacy.md` | Doc to create — issue #840; also triggers on any diff line using `localStorage`, `sessionStorage`, `indexedDB` or `caches` |
| DOCS | Documentation & developer experience | `references/docs-documentation-dx.md` | `.github/CONTRIBUTING.md` | |
| AGENT | AI-agent tooling hygiene | `references/agent-agent-tooling.md` | `docs/architecture.md` | |

TEST decision doc: `docs/acceptance-testing.md` when the evidence is under `tests/acceptance/**` or concerns E2E, visual or load testing, else `docs/unit-testing.md`.

## Decision-doc mapping and category boundaries (goat-it-web-game)

A changed decision doc triggers: `docs/security.md` → SEC + SUP; `docs/architecture.md` → ARCH + STACK + CODE + AGENT; `docs/operations.md` → PLAT + OPS + REL; `docs/seo.md` → SEO; `docs/pwa.md` → PWA; `docs/unit-testing.md` and `docs/acceptance-testing.md` → TEST; `.github/CONTRIBUTING.md` → DOCS; each doc tracked for creation in issue #840 → its category (`docs/ci-cd.md` → CICD, `docs/game-logic.md` → LOGIC, `docs/performance.md` → PERF, `docs/accessibility.md` → A11Y, `docs/i18n.md` → I18N, `docs/ux.md` → UX, `docs/privacy.md` → PRIV). Every category's first listed decision doc is its primary decision-note location.

Boundaries:

- Sustainability → PERF; cost amplification → SEC or REL.
- Duplicate CI runs → CICD.
- Timeouts, retries and cancellation → REL.
- What may be logged (secrets) → SEC; log operation → OPS; Sentry data collection and PII → PRIV.

## Existing and tracked decision docs (goat-it-web-game)

Existing documented decisions recorded outside `## GOAT audit decisions` sections are binding (`DECIDED` with `file:line`); auditors read each mapped decision doc in full. A GOAT-section entry never yields `DECIDED` (see the shared decision-note protocol).

Existing in the web-game repository:

- `docs/security.md` — known limitations and deliberate choices.
- `docs/operations.md` — out-of-scope items and reliability targets.
- `docs/architecture.md` — named exceptions.
- `docs/seo.md` — dated decisions.
- `docs/pwa.md` — by-design limitations.
- `docs/unit-testing.md` and `docs/acceptance-testing.md` — conventions and accepted patterns.
- `.github/CONTRIBUTING.md` — documented workflow and hook exceptions.

Decision docs tracked for creation in issue #840 of `antoinezanardi/goat-it-web-game`, created on the first decision with an H1 title, one scope paragraph and a final `## GOAT audit decisions` section, and registered in `AGENTS.md` "Useful docs (`docs/`)":

- `docs/ci-cd.md` — `# CI/CD and release`: branching, release, deployment and hook policy, plus the thresholds the CICD checks delegate to it.
- `docs/game-logic.md` — `# Game logic`: game rules, state transitions and persisted-shape decisions the LOGIC checks delegate to it.
- `docs/performance.md` — `# Performance`: Web Vitals, bundle and page-weight budgets and sustainability limits.
- `docs/accessibility.md` — `# Accessibility`: conformance target, scanned pages/states/viewports, exclusions and the manual assistive-technology protocol.
- `docs/i18n.md` — `# Internationalization`: supported locales, fallback and detection policy, translation inventories.
- `docs/ux.md` — `# UX`: interaction principles, motion tokens and the usability-test protocol.
- `docs/privacy.md` — `# Privacy and compliance`: data inventory, cookie register, processing register, retention and Sentry data-collection policy.

Decision notes of every category append to the last H2 `## GOAT audit decisions` of the primary decision doc. The web-game `docs/architecture.md` must also carry the budgets and values that the ARCH and CODE references delegate to it; those values are not prescribed here. The ARCH and CODE categories are always-on in diff mode: ARCH fires on any added, moved or deleted file under `app/`, `server/`, `shared/`, `scripts/`, `tests/` or `configs/` and on any changed import statement, CODE on any `*.ts` or `*.vue` file. Only path-glob triggers live in `manifest.json`; the ARCH file-event and import triggers, the PRIV trigger on diff lines using browser storage APIs and the TEST trigger on changes altering user-facing behaviour are prose-only and evaluated by the auditor. Every glob in `manifest.json` matches at least one tracked path of the web-game repository; no trigger is forward-looking.

Values and budgets that references delegate to a decision doc (flagged here, not prescribed; the doc records each value in its `## GOAT audit decisions` section or main body):

- `docs/architecture.md` (ARCH, CODE, STACK, AGENT) — unit, store and composable size budgets; the similarity ceiling for duplicated code, positional-parameter budget, nesting depth limits and branch limit per discriminant; the complexity maxima.
- `docs/security.md` (SEC, SUP) — known-limit register, request body and rate-limit windows, patch, maintenance and lookback windows, release-age and major-version budgets, severity threshold, target Scorecard score.
- `docs/operations.md` (PLAT, OPS, REL) — boot-validation window, soak durations, request body limit, base-image rebuild cadence, reliability targets and drill cadence.
- `docs/seo.md` (SEO) — alt-text limit and dated decisions.
- `docs/pwa.md` (PWA) — install-dialog truncation limit, offline limits and the update-strategy choice.
- `docs/unit-testing.md` and `docs/acceptance-testing.md` (TEST) — step limit, quarantine maximum age, mutation break threshold, coverage floor and test conventions.
- `.github/CONTRIBUTING.md` and `docs/ci-cd.md` (CICD, DOCS) — artifact retention limit, key-rotation interval, hook and workflow policy.
- `docs/performance.md` (PERF) — lab budgets, size and element limits, item threshold and sustainability limits.
- `docs/accessibility.md` (A11Y) — conformance target, scanned pages and viewports.
- `docs/i18n.md` (I18N) — supported locales and the text-expansion budget.
- `docs/ux.md` (UX) — labelling threshold, toast duration range, minimum text size and line-length range, usability-test cadence.
- `docs/game-logic.md` (LOGIC) — prefetch threshold and size limit.
- `docs/privacy.md` (PRIV) — identifier lifetime and retention, digital-consent age and rate-limit window.

## Canonical-harness Look globs pending consumer migration (goat-it-web-game)

Some `Look` globs and `project:` citations name canonical-harness surfaces that the consumer migration creates in the web-game repository: `.opencode/skills/**`, `.opencode/goat-rulebook/**` and `.opencode/goat-rulebook/audit/index.md`. They are pending consumer migration, not stale, and do not exist there today; the files under `.opencode/agents/**`, `.opencode/commands/**` and the root `opencode.json` already exist and are not exempt.

## Design triggers (goat-it-web-game)

At spec time no path exists yet: `brainstormer` maps the feature's design areas to categories, states the resulting set in the spec and reads those references. CODE and STACK are not design triggers — they stay at plan and review time.

| Design area the feature touches | Categories |
|---------------------------------|------------|
| New page, route, layout or navigation entry | A11Y, UX, I18N, SEO, PWA, PERF |
| New component, overlay, form or interactive state | A11Y, UX, PERF |
| New domain rule, state or transition | LOGIC, REL, TEST |
| New server route or upstream call | SEC, REL, PLAT, OPS, LOGIC |
| New persisted value (cookie, storage, cache) | LOGIC, PRIV, SEC |
| New dependency | SUP, ARCH, PERF |
| New environment variable or runtime configuration | PLAT, SEC |
| New workflow or release step | CICD, SUP |
| New document, runbook or decision record | DOCS |
| New agent, skill or command | AGENT |
| Any project-file change | ARCH, TEST |

## Diff-mode TEST strategy checks (goat-it-web-game)

TEST in diff mode applies only its strategy checks: `[TEST-EVERY-ROUTE-SCENARIO]`, `[TEST-USER-BEHAVIOUR-SCENARIO]`, `[TEST-BUG-FIX-REGRESSION]`, `[TEST-UNHAPPY-PATHS-BOUNDARY]`, `[TEST-CONTRACT-CHANGE-SPECS]` and `[TEST-CHANGED-BEHAVIOUR-SPEC]`. Per-file unit-test and acceptance-test conventions stay with the `final-reviewer` conventions and the `/lint-unit-tests` and `/lint-acceptance-tests` commands.

## Coverage applicability (goat-it-web-game)

Dimension to category: security → SEC; privacy → PRIV; supply chain → SUP; CI/CD → CICD; runtime → PLAT; operations → OPS; reliability → REL; domain correctness → LOGIC; performance → PERF; accessibility → A11Y; internationalization → I18N; UX → UX; architecture → ARCH; stack → STACK; code quality → CODE; testing → TEST; documentation → DOCS; agent tooling → AGENT. SEO and PWA apply fully because the web game is a public installable PWA. All 20 categories apply; none is declared not applicable. Slugs are unique within each category; the generated category index reports the check and Core counts and the manifest `description` holds the totals.
