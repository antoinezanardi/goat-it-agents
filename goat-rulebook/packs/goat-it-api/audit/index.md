## Repository decision-doc mapping (goat-it-api)

| Code | Category | Decision doc(s) |
|------|----------|-----------------|
| SEC | Application security | `docs/security.md` |
| SUP | Supply chain & dependencies | `docs/security.md` |
| CICD | CI/CD, release & repository governance | `docs/ci-cd.md` |
| PLAT | Runtime platform (containers, config, deployment) | `docs/operations.md` |
| OPS | Observability & operations | `docs/operations.md` |
| REL | Reliability & resilience | `docs/operations.md` |
| LOGIC | Domain logic & data correctness | `docs/domain-logic.md` |
| PERF | Performance | `docs/performance.md` |
| I18N | Localization & Accept-Language handling | `docs/i18n.md` |
| API | HTTP contract, OpenAPI, versioning, errors | `docs/api-contract.md` |
| DATA | MongoDB schema, indexes, migrations, integrity | `docs/data-model.md`, `docs/migrations.md` |
| ARCH | Architecture & design | `docs/architecture.md` |
| STACK | Framework & stack correctness | `docs/architecture.md` |
| CODE | Code quality & conventions | `docs/architecture.md` |
| TEST | Testing & QA | `docs/unit-tests.md` for evidence under `tests/unit/**`, `*.spec.ts`, `configs/vitest/**` or `configs/stryker/**`; `docs/acceptance-tests.md` for evidence under `tests/acceptance/**` or `configs/cucumber/**` |
| PRIV | Privacy & compliance | `docs/privacy.md` |
| DOCS | Documentation & DX | `.github/CONTRIBUTING.md` |
| AGENT | AI-agent tooling hygiene | `docs/architecture.md` |

This table names each category's primary decision docs; `manifest.json` `decisionDocs` also lists the further documents its shared checks cite, and a change to any of them triggers the category. A changed data-model or migrations decision doc triggers DATA. Every category's first listed decision doc is its primary decision-note location; TEST uses the conditional mapping above.

## Category boundaries (goat-it-api)

- Query and response performance → PERF.
- Input-validation attack surface and authentication → SEC; HTTP error shape and status mapping → API.
- What may be logged (secrets, PII) → SEC; log operation and shipping → OPS; error-tracker data collection and PII → PRIV.
- Domain invariants → LOGIC; schema and index definitions → DATA.
- Duplicate CI runs and workflow governance → CICD.
- Timeouts, retries and cancellation → REL.
- Agent instruction files and agent tooling hygiene → AGENT; human documentation drift → DOCS.

## Design triggers (goat-it-api)

At spec time no path exists yet: `brainstormer` maps the feature's design areas to categories, states the resulting set in the spec and reads those references. CODE and STACK are not design triggers — they stay at plan and review time.

| Design area the feature touches | Categories |
|---------------------------------|------------|
| New endpoint, route or controller action | API, SEC, REL, TEST (+ I18N if localized, + LOGIC if it carries a domain rule) |
| New domain rule, state or transition | LOGIC, TEST |
| New DTO or published contract | API, SEC, TEST |
| New persisted model or field | DATA, LOGIC, PERF, PRIV, TEST |
| New dependency | SUP, ARCH, PERF |
| New environment variable or runtime configuration | PLAT, SEC |
| New workflow or release step | CICD, SUP |
| New document, runbook or decision record | DOCS |
| New agent, skill or command | AGENT |
| New locale or translation behaviour | I18N, API |
| Any project-file change | ARCH, TEST |

Changed import lines additionally trigger ARCH during diff and plan modes.

## Existing documented decisions honored as DECIDED (goat-it-api)

Existing documented decisions recorded in the mapped decision documents outside their `## GOAT audit decisions` sections are binding audit decisions in addition to the GOAT decision-note entries: auditors read each mapped decision doc in full and cite `file:line` with outcome `DECIDED` for a known limitation documented outside a GOAT section. A `## GOAT audit decisions` entry never yields `DECIDED`: it records a past decision history and, until its checklist amendment lands, a matching finding is reported as `FAIL` with `decision recorded, checklist not yet amended — <doc>:<line>` (`audit/index.md` §7).

- `docs/security.md` — known limitations (rate limiting; `pino-http` request-metadata limitation; body-bearing handler deadline; missing `SECURITY.md`) and deliberate choices.
- `docs/operations.md` — out-of-scope items (automatic rollback, remote log shipping, Kubernetes probes; a numeric-SLO deferral is not honored, since numeric targets are required) and reliability targets.
- `docs/architecture.md` — accepted exceptions, published-surface decisions and intentionally-500 write errors.
- `docs/ci-cd.md` — documented branching, release, deployment and hook exceptions.
- `docs/domain-logic.md` — known limitations and stated write-time/read-time enforcement.
- `docs/performance.md` — known limitations (unindexed filter fields, completeness scans, read-after-write round trips; an unbounded list limit is not an accepted limitation).
- `docs/i18n.md` — documented locale, fallback and applicability policy.
- `docs/api-contract.md` — known limitations (versioning prefix, pagination, 500 error code, CORS header mismatch; unbounded page sizes and arrays are not accepted limitations).
- `docs/data-model.md` and `docs/migrations.md` — migrations and published persistence contracts.
- `docs/privacy.md` — data inventory, retention and logging policy, including request-metadata limitation and log-retention ownership.
- `docs/unit-tests.md` and `docs/acceptance-tests.md` — documented conventions and deliberate exceptions.
- `.github/CONTRIBUTING.md` — documented workflow and hook exceptions.

All mapped decision docs exist today. Creating a missing mapped doc uses the shared decision-note protocol (`audit/index.md` §7), including `AGENTS.md` "Useful docs (`docs/`)" registration when both files are on the edit allowlist.

## Diff-mode TEST strategy checks (goat-it-api)

TEST in diff mode applies only its strategy checks: `[TEST-EVERY-ROUTE-SCENARIO]`, `[TEST-USER-BEHAVIOUR-SCENARIO]`, `[TEST-BUG-FIX-REGRESSION]`, `[TEST-UNHAPPY-PATHS-BOUNDARY]`, `[TEST-CONTRACT-CHANGE-SPECS]` and `[TEST-CHANGED-BEHAVIOUR-SPEC]`. Per-file unit-test and acceptance-test conventions stay with `audit/unit-tests.md` / `audit/acceptance-tests.md` and the final-reviewer conventions.

## Canonical-harness Look globs pending consumer migration (goat-it-api)

Some `Look` globs and `project:` citations name canonical-harness surfaces that the consumer migration creates in the API repository: `.opencode/skills/**`, `.opencode/goat-rulebook/**`, `.opencode/goat-rulebook/audit/index.md` and `.opencode/goat-rulebook/audit/references/**`. They are pending consumer migration, not stale, and do not exist there today; `.opencode/agents/**`, `.opencode/commands/**` and the root `opencode.json` already exist and are not exempt.

## Coverage applicability (goat-it-api)

All 18 categories apply to this repository; none is declared not applicable. The pack meets the strict Goat Audit authoring standard: criteria are outcome-based and reference the mapped decision docs; checks carry unique stable slugs, and `scripts/rulebook/compose.py` reports check and Core totals.
