# PRIV — Privacy, compliance & legal

Personal-data and legal posture of the Goat It API: the processing inventory and data minimization, what logs and telemetry may carry, retention, deletion and export triggers, third-party processing and international transfers, the GDPR division of responsibility with the consuming client, and maintenance of the privacy decision record. Checks that depend on facts outside the repository are `manual` and need maintainer or legal confirmation. This is not legal advice.

**Decision doc:** `docs/privacy.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** log operation, rotation and alerting → OPS · secret storage, API-key hashing and exposure → SEC · schema shapes and field constraints → DATA · error-tracking client initialization, sampling and release tagging → OPS · licence inventory of dependencies → SUP · authentication and authorization behaviour → SEC

## Contents

- [1. Data inventory and minimization](#1-data-inventory-and-minimization)
- [2. Logs and telemetry](#2-logs-and-telemetry)
- [3. Retention and deletion](#3-retention-and-deletion)
- [4. Third parties and transfers](#4-third-parties-and-transfers)
- [5. Legal posture](#5-legal-posture)
- [6. Privacy documentation maintenance](#6-privacy-documentation-maintenance)
- [Sources](#sources)

## 1. Data inventory and minimization

- **[PRIV-PROCESSING-INVENTORY-MATCHES-PERSISTED-DATA] Processing inventory matches persisted data** — The documented processing inventory matches the persisted data model and published persistence contracts one-to-one, covering each processing activity's fields, purpose, recipients, storage location and retention.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/*.md`, `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [1], [3], project: docs/privacy.md
- **[PRIV-PERSISTED-DATA-WITHIN-INVENTORY] Persisted data stays within the documented inventory** — No persisted record falls outside the documented processing inventory of content data.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `src/contexts/**`, `src/infrastructure/database/**`, `src/contexts/question/contracts/persistence/**`, `src/contexts/question-theme/contracts/persistence/**` · Src: [2], [3], project: docs/privacy.md
- **[PRIV-AUTHOR-DATA-MINIMAL] Author data remains minimal** — Stored author data matches the documented minimal data contract and contains no identifying or account-linkage field beyond it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/question-author/**`, `src/contexts/question/domain/constants/**` · Src: [2], project: docs/privacy.md
- **[PRIV-REQUEST-DATA-FLOW-MINIMIZATION] Request data flow enforces minimization** — Only validated fields documented in the request data flow reach persistence; unvalidated or extra request fields are never stored.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/application/dto/**`, `src/app/filters/global-exception/**`, `docs/architecture.md` · Src: [2], project: docs/privacy.md
- **[PRIV-API-KEYS-SERVICE-CREDENTIALS-ONLY] API keys are service credentials only** — API keys authenticate the server-side consumer only, are never persisted and derive no per-user identity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/providers/services/app-config.service.ts`, `src/infrastructure/api/config/schemas/env.schema.ts`, `src/infrastructure/api/auth/**` · Src: [2], [6], project: docs/privacy.md
- **[PRIV-TEST-ENVIRONMENTS-SYNTHETIC-ONLY] Test environments hold only synthetic content** — Tracked test environments, fixtures and generated payloads contain only synthetic data; no real person, token or production record exists in tracked test assets.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `env/.env.test`, `tests/shared/utils/faketories/**`, `tests/acceptance/support/fixtures/**`, `tests/acceptance/support/payloads/**` · Src: [1], project: docs/privacy.md

## 2. Logs and telemetry

- **[PRIV-LOGS-EXCLUDE-PERSONAL-DATA-SECRETS] Logs exclude personal data and request secrets** — Application logs are free of personal data, request bodies, authorization headers and credential values, matching the documented logging policy.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `src/app/helpers/logger.helpers.ts`, `src/app/app.module.ts`, `src/app/filters/global-exception/**`, `src/**` · Src: [2], [8], project: docs/privacy.md
- **[PRIV-LOGGING-CONFIGURATION-ENFORCES-POLICY] Logging configuration enforces the policy** — Logging configuration enforces an allow-list and redaction policy that prevents request headers, credentials, client addresses and user agents from reaching log output by default.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `src/app/helpers/logger.helpers.ts`, `src/app/app.module.ts`, `docs/*.md` · Src: [8], [9], project: docs/privacy.md
- **[PRIV-UNKNOWN-ERROR-LOGGING-NO-REQUEST-DATA] Unknown-error logging exposes no request data** — Unknown failures log only the documented non-request-derived error identity server-side and return a generic 500 body with no internal detail.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/shared/application/dto/api-response-exception/**` · Src: [2], [8], project: docs/privacy.md
- **[PRIV-ERROR-TRACKERS-SCRUB-DATA-SOURCE] Error trackers scrub data at the source** — When an error-tracking client is present, its data collection is denied at the source for user identity, cookies, headers, bodies, query strings and IP-derived data before any event leaves the server.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `package.json`, `src/app/app.module.ts`, `src/app/helpers/logger.helpers.ts`, `src/infrastructure/api/server/**` · Src: [2], [8], project: docs/privacy.md
- **[PRIV-LOG-RETENTION-ROTATION-RECORDED] Log retention and rotation are recorded** — The privacy decision record states the retention, access and rotation or deletion terms for application and host logs, including when the hosting layer owns them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md`, `.github/workflows/deploy-to-production.yml` · Src: [7], project: docs/privacy.md
- **[PRIV-NO-ADHOC-PAYLOAD-LOGGING] No ad-hoc payload logging remains** — Production and development code paths emit no request or response bodies, request-bearing error details or secrets through console or ad-hoc logging.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**`, `tests/acceptance/support/helpers/setup/**` · Src: [8], project: docs/privacy.md
- **[PRIV-LOG-FIELDS-MINIMAL] Log fields stay minimal** — No log line carries client-identifying metadata beyond the documented minimal fields, and any request identifier is a random opaque value independent of client data.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/helpers/logger.helpers.ts`, `src/app/app.module.ts`, `src/shared/infrastructure/http/middlewares/**` · Src: [8], [9], project: docs/privacy.md
- **[PRIV-ERROR-RESPONSES-NO-PERSONAL-DATA-INTERNALS] Error responses expose no personal data or internals** — Client-facing error responses expose only the documented safe error fields for their status: domain action details for 4xx and the generic message for unknown 5xx, with no persistence internals, stack traces or key material.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/shared/infrastructure/http/errors/**` · Src: [2], project: docs/security.md §Error handling

## 3. Retention and deletion

- **[PRIV-RETENTION-CONCLUSION-RECORDED-DATED] Retention conclusion is recorded and dated** — The privacy decision record states the retention conclusion for persisted data and log metadata, its review date and the condition that reopens it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md` · Src: [2], [7], project: docs/privacy.md
- **[PRIV-CONTENT-RETENTION-PRODUCT-RULE] Content retention is recorded as a product rule** — The privacy decision record states that content retention is a product rule and that archiving is a content-status transition rather than deletion or anonymization.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question-theme/domain/constants/**`, `docs/*.md` · Src: [2], project: docs/privacy.md
- **[PRIV-PERSONAL-DATA-TRIGGER-DELETION-EXPORT] Personal-data trigger ships deletion and export** — The privacy decision record requires that any future personal-data processing ships with its documented purpose, retention, deletion and export paths in the same change.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/*.md`, `src/contexts/**` · Src: [2], [3], project: docs/privacy.md
- **[PRIV-API-STATELESS-NO-CLIENT-STATE] API holds no per-client state** — Authentication and locale handling are stateless per request: no per-client state, session or cache is persisted or retained.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**`, `src/infrastructure/api/auth/**`, `src/infrastructure/api/config/**` · Src: [2], project: docs/privacy.md
- **[PRIV-ARCHIVING-NOT-PRIVACY-OPERATION] Archiving is never documented as a privacy operation** — The privacy record, domain guide and API documentation agree that archiving changes content status and performs no personal-data deletion or anonymization.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `src/contexts/question/domain/constants/**`, `src/contexts/question-theme/domain/constants/**` · Src: [2], project: docs/privacy.md

## 4. Third parties and transfers

- **[PRIV-ONLY-REVIEWED-PROCESSING-RECEIVES-DATA] Only documented privacy-reviewed processing receives data** — External data transfers are limited to the privacy-reviewed processing named in the privacy record, with transferred fields, data-collection denials and scrubbing configuration matching that record.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `package.json`, `src/**`, `pnpm-lock.yaml` · Src: [4], project: docs/privacy.md
- **[PRIV-DATABASE-HOSTING-MATCHES-RECORDED-ARRANGEMENT] Database hosting path matches the recorded arrangement** — The live production database and deployment provider matches the self-hosted processing arrangement recorded in the privacy decision record; the maintainer confirms the provider and records the confirmation in `docs/privacy.md`, and no managed or third-party hosting processor is used outside that record.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Look: `env/.env.example`, `docker/goat-it-api-acceptance-tests/**`, `.github/workflows/deploy-to-production.yml` · Src: [4], [11], project: docs/privacy.md
- **[PRIV-INTERNATIONAL-TRANSFERS-CONCLUSION-DATED] International transfers conclusion is dated** — The privacy decision record states and dates the international-transfer conclusion for the documented processing activities and records the condition that revisits it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md` · Src: [11], project: docs/privacy.md
- **[PRIV-PROCESSOR-AGREEMENT-TRIGGER-RECORDED] Processor-agreement trigger is recorded** — The privacy decision record names, for any adopted managed processor, the transferred data and the agreement and safeguard required in the same change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md` · Src: [4], [11], project: docs/privacy.md

## 5. Legal posture

- **[PRIV-GDPR-POSTURE-EXPLICIT-DATED] GDPR posture is explicit and dated** — The privacy decision record states and dates the GDPR posture for persisted data and for request metadata in logs, including the separately assessed handling for that metadata.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/*.md` · Src: [1], [2], project: docs/privacy.md
- **[PRIV-CONTROLLER-RESPONSIBILITY-CONSUMING-CLIENT] Controller responsibility sits with the consuming client** — The privacy decision record assigns controller responsibility to the consuming client and requires any change that introduces personal-data collection to move or share that responsibility explicitly.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/*.md` · Src: [1], [10], project: docs/privacy.md
- **[PRIV-DATA-SUBJECT-RIGHTS-ANSWER-ACTUAL-DATA] Data-subject rights answer describes the actual data set** — The privacy decision record defines what a data-subject rights request returns from the actual data set and names its channel and owner.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `.github/CONTRIBUTING.md` · Src: [5], project: docs/privacy.md

## 6. Privacy documentation maintenance

- **[PRIV-PRIVACY-RECORD-CHANGES-DATA-MODEL] Privacy record changes with the data model** — Every change to persisted fields, log fields or third-party integrations updates the privacy decision record in the same change, and the record matches the current data model.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/*.md`, `src/contexts/**/contracts/persistence/**`, `src/contexts/**/infrastructure/persistence/**` · Src: [1], project: docs/privacy.md
- **[PRIV-PRIVACY-RECORD-REGISTERED-NO-PENDING-ITEMS] Privacy record is registered with no unowned pending item** — The privacy decision record is registered in the root agent guide, and every pending statement in it names an open issue or recorded decision.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `docs/*.md` · Src: [1], project: AGENTS.md

## Sources

[1] GDPR.eu — GDPR checklist for data controllers: https://gdpr.eu/checklist/ (fetched 2026-11-04)
[2] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[3] GDPR.eu — Art. 30 GDPR: Records of processing activities: https://gdpr.eu/article-30-records-of-processing-activities/ (fetched 2026-11-04)
[4] GDPR.eu — Art. 28 GDPR: Processor: https://gdpr.eu/article-28-processor/ (fetched 2026-11-04)
[5] GDPR.eu — Art. 13 GDPR: Information to be provided: https://gdpr.eu/article-13-personal-data-collected/ (fetched 2026-11-04)
[6] GDPR.eu — Art. 32 GDPR: Security of processing: https://gdpr.eu/article-32-security-of-processing/ (fetched 2026-11-04)
[7] CNIL — Les durées de conservation des données: https://www.cnil.fr/fr/passer-laction/les-durees-de-conservation-des-donnees (fetched 2026-11-04)
[8] OWASP — Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (fetched 2026-11-04)
[9] pino — Redaction: https://getpino.io/#/docs/redaction (fetched 2026-11-04)
[10] GDPR.eu — Art. 4 GDPR: Definitions: https://gdpr.eu/article-4-definitions/ (fetched 2026-11-04)
[11] GDPR-info — Art. 44 GDPR: General principle for transfers: https://gdpr-info.eu/art-44-gdpr/ (fetched 2026-11-04)
