# PRIV — Privacy, compliance & legal

Personal-data and legal posture of the Goat It API: the processing inventory and data minimization, what logs and telemetry may carry, retention, deletion and export triggers, third-party processing and international transfers, the GDPR division of responsibility with the consuming client, and maintenance of the privacy decision record. Checks that depend on facts outside the repository are `manual` and need maintainer or legal confirmation. This is not legal advice.

**Decision doc:** `docs/privacy.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** log operation, rotation and alerting → OPS · secret storage, API-key hashing and exposure → SEC · schema shapes and field constraints → DATA · error-tracking client initialization, sampling and release tagging → OPS · licence inventory of dependencies → SUP · authentication and authorization behaviour → SEC

## Contents

- [1. Data inventory and minimization](#1-data-inventory-and-minimization)
- [2. Retention and deletion](#2-retention-and-deletion)
- [3. Third parties and transfers](#3-third-parties-and-transfers)
- [4. Legal posture](#4-legal-posture)
- [5. Data-subject rights](#5-data-subject-rights)
- [Sources](#sources)

## 1. Data inventory and minimization

- **[PRIV-AUTHOR-DATA-MINIMAL] Author data remains minimal** — Stored author data matches the documented minimal data contract and contains no identifying or account-linkage field beyond it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/question-author/**`, `src/contexts/question/domain/constants/**` · Src: [2], project: docs/privacy.md
- **[PRIV-API-KEYS-SERVICE-CREDENTIALS-ONLY] API keys are service credentials only** — API keys authenticate the server-side consumer only, are never persisted and derive no per-user identity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/providers/services/app-config.service.ts`, `src/infrastructure/api/config/schemas/env.schema.ts`, `src/infrastructure/api/auth/**` · Src: [2], [4], project: docs/privacy.md

## 2. Retention and deletion

- **[PRIV-CONTENT-RETENTION-PRODUCT-RULE] Content retention is recorded as a product rule** — The privacy decision record states that content retention is a product rule and that archiving is a content-status transition rather than deletion or anonymization.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/domain/constants/**`, `src/contexts/question-theme/domain/constants/**`, `docs/*.md` · Src: [2], project: docs/privacy.md
- **[PRIV-API-STATELESS-NO-CLIENT-STATE] API holds no per-client state** — Authentication and locale handling are stateless per request: no per-client state, session or cache is persisted or retained.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**`, `src/infrastructure/api/auth/**`, `src/infrastructure/api/config/**` · Src: [2], project: docs/privacy.md
- **[PRIV-ARCHIVING-NOT-PRIVACY-OPERATION] Archiving is never documented as a privacy operation** — The privacy record, domain guide and API documentation agree that archiving changes content status and performs no personal-data deletion or anonymization.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `src/contexts/question/domain/constants/**`, `src/contexts/question-theme/domain/constants/**` · Src: [2], project: docs/privacy.md

## 3. Third parties and transfers

- **[PRIV-DATABASE-HOSTING-MATCHES-RECORDED-ARRANGEMENT] Database hosting path matches the recorded arrangement** — The live production database and deployment provider matches the self-hosted processing arrangement recorded in the privacy decision record; the maintainer confirms the provider and records the confirmation in `docs/privacy.md`, and no managed or third-party hosting processor is used outside that record.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Look: `env/.env.example`, `docker/goat-it-api-acceptance-tests/**`, `.github/workflows/deploy-to-production.yml` · Src: [3], [6], project: docs/privacy.md

## 4. Legal posture

- **[PRIV-CONTROLLER-RESPONSIBILITY-CONSUMING-CLIENT] Controller responsibility sits with the consuming client** — The privacy decision record assigns controller responsibility to the consuming client and requires any change that introduces personal-data collection to move or share that responsibility explicitly.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/*.md` · Src: [1], [5], project: docs/privacy.md

## 5. Data-subject rights

- **[PRIV-RIGHTS-ANSWER-FROM-ACTUAL-DATA] The rights answer is defined from actual data** — The privacy decision record defines what a data-subject rights request returns from the actual data set and names its channel and owner.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `docs/*.md`, `.github/CONTRIBUTING.md` · Src: [7], project: docs/privacy.md

## Sources

[1] GDPR.eu — GDPR checklist for data controllers: https://gdpr.eu/checklist/ (fetched 2026-11-04)
[2] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[3] GDPR.eu — Art. 28 GDPR: Processor: https://gdpr.eu/article-28-processor/ (fetched 2026-11-04)
[4] GDPR.eu — Art. 32 GDPR: Security of processing: https://gdpr.eu/article-32-security-of-processing/ (fetched 2026-11-04)
[5] GDPR.eu — Art. 4 GDPR: Definitions: https://gdpr.eu/article-4-definitions/ (fetched 2026-11-04)
[6] GDPR-info — Art. 44 GDPR: General principle for transfers: https://gdpr-info.eu/art-44-gdpr/ (fetched 2026-11-04)
[7] GDPR.eu — Art. 13 GDPR: Information to be provided: https://gdpr.eu/article-13-personal-data-collected/ (fetched 2026-11-04)
