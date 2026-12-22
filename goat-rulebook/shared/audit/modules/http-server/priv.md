# PRIV — http-server module

## Data inventory and minimization

- **[PRIV-PROCESSING-INVENTORY-DOCUMENTED] Processing inventory is documented and matches the data** — The privacy decision record lists every processing activity (for example persisted data, cookies and client stores, server logs, client IP for rate limiting, error-monitoring events, uptime probes, upstream calls and host or proxy logs) with fields or data categories, purpose, recipients, transfers, storage location and retention, and matches the persisted data model and published persistence contracts one-to-one.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[PRIV-PERSISTED-DATA-WITHIN-INVENTORY] Persisted data stays within the documented inventory** — No persisted record falls outside the documented processing inventory.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [3], [2], project: @decision
- **[PRIV-REQUEST-DATA-FLOW-MINIMIZATION] Request data flow enforces minimization** — Only validated fields documented in the request data flow reach persistence; unvalidated or extra request fields are never stored.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision
- **[PRIV-RATE-LIMITER-IP-INVENTORIED] Rate-limiter IP processing inventoried** — The processing record states that the client IP is held only in memory for the documented rate-limit window, is never logged or persisted, and is processed for security and availability under a stated legal basis.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision

## Logs and telemetry

- **[PRIV-LOG-FIELDS-MINIMAL] Log fields stay minimal** — No log line carries client-identifying metadata beyond the documented minimal fields, and any request identifier is a random opaque value independent of client data.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [5], project: @decision

## Retention and deletion

- **[PRIV-LOG-RETENTION-ROTATION-RECORDED] Log retention and rotation are recorded** — The privacy decision record states the retention, access and rotation or deletion terms for application and host logs, including the deployed runtime's rotation settings (for example a maximum size and file count) and logs the hosting layer owns.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [12], [13], project: @decision
- **[PRIV-RETENTION-CONCLUSION-RECORDED-DATED] Retention conclusion is recorded and dated** — The privacy decision record states the retention conclusion for persisted data and log metadata, its review date and the condition that reopens it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [6], project: @decision
- **[PRIV-PERSONAL-DATA-TRIGGER-DELETION-EXPORT] Personal-data trigger ships deletion and export** — The privacy decision record requires that any new personal-data processing ships with its documented purpose, retention, deletion and export paths in the same change.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], [2], project: @decision

## Third parties and transfers

- **[PRIV-ONLY-REVIEWED-PROCESSING-RECEIVES-DATA] Only documented privacy-reviewed processing receives data** — External data transfers are limited to the privacy-reviewed processing named in the privacy record, with transferred fields, data-collection denials and scrubbing configuration matching that record.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], project: @decision
- **[PRIV-HOSTING-DPA-SIGNED] Hosting provider DPA signed** — An Art. 28 contract covers every hosting provider that processes personal data for the service, including sub-processors, breach notification and deletion or return of data at contract end.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [7]
- **[PRIV-INTERNATIONAL-TRANSFERS-CONCLUSION-DATED] International transfers conclusion is dated** — The privacy decision record states and dates the international-transfer conclusion for the documented processing activities and records the condition that revisits it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], project: @decision
- **[PRIV-TRANSFER-IMPACT-ASSESSED] Transfer impact assessment documented** — A short transfer impact assessment covers each recipient outside the EU: legal route (adequacy such as the EU-US Data Privacy Framework first, SCC fallback), public-authority access risk and supplementary measures.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [9], [10], project: @decision
- **[PRIV-PROCESSOR-AGREEMENT-TRIGGER-RECORDED] Processor-agreement trigger is recorded** — The privacy decision record names, for any adopted managed processor, the transferred data and the agreement and safeguard required in the same change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [8], project: @decision

## Legal posture

- **[PRIV-GDPR-POSTURE-EXPLICIT-DATED] GDPR posture is explicit and dated** — The privacy decision record states and dates the GDPR posture for persisted data and for request metadata in logs, including the separately assessed handling for that metadata.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [3], project: @decision

## Data-subject rights

- **[PRIV-RIGHTS-PROCEDURE-DOCUMENTED] Rights procedure documented** — A procedure names the owner, intake channel, proportionate identity verification, search locations, response templates, a request log and the one-month response deadline, defines what a request returns from the actual data set, and explains what is and is not retained when no accounts exist.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11], [1], project: @decision

## Records and documentation

- **[PRIV-PRIVACY-RECORD-CHANGES-DATA-MODEL] Privacy record changes with the data model** — Every change to persisted fields, log fields or third-party integrations updates the privacy decision record in the same change, and the record matches the current data model.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], project: @decision
- **[PRIV-PRIVACY-RECORD-REGISTERED-NO-PENDING-ITEMS] Privacy record is registered with no unowned pending item** — The privacy decision record is registered in the root agent guide, and every pending statement in it names an open issue or recorded decision.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision
- **[PRIV-ART-30-RECORD-DPIA-SCREENING] Art. 30 record and DPIA screening maintained** — A dated record of processing activities exists and is updated on change (the Art. 30(5) small-organisation exemption is not assumed for a continuously operated public service), and a screening note explains why no full DPIA is required (no systematic monitoring, no large-scale special-category data, no innovative high-risk processing), to revisit when tracking or accounts are added.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [2], project: @decision
- **[PRIV-BREACH-PROCEDURE-DOCUMENTED] Personal-data breach procedure** — A breach procedure names owners and covers detection, containment, risk assessment, supervisory-authority notification within 72 hours and user communication when the risk is high.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1]

## Sources

[1] GDPR.eu — GDPR checklist for data controllers: https://gdpr.eu/checklist/ (fetched 2026-11-04)
[2] GDPR.eu — Art. 30 GDPR: Records of processing activities: https://gdpr.eu/article-30-records-of-processing-activities/ (fetched 2026-11-04)
[3] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[4] OWASP — Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (fetched 2026-11-04)
[5] pino — Redaction: https://getpino.io/#/docs/redaction (fetched 2026-11-04)
[6] CNIL — Les durées de conservation des données: https://www.cnil.fr/fr/passer-laction/les-durees-de-conservation-des-donnees (fetched 2026-11-04)
[7] GDPR.eu — Art. 28 GDPR: Processor: https://gdpr.eu/article-28-processor/ (fetched 2026-11-04)
[8] GDPR-info — Art. 44 GDPR: General principle for transfers: https://gdpr-info.eu/art-44-gdpr/ (fetched 2026-11-04)
[9] Sentry — Data Processing Addendum — https://sentry.io/legal/dpa/ — fetched 2026-10-31 (5.1.0, 29 May 2024)
[10] European Commission — EU-US data transfers — https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/eu-us-data-transfers_en — fetched 2026-10-31 (DPF adequacy 10 July 2023)
[11] GDPR.eu — Art. 13 GDPR: Information to be provided: https://gdpr.eu/article-13-personal-data-collected/ (fetched 2026-11-04)
[12] Mercari Production Readiness Checklist — Pre-production Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-10-31 (repo master)
[13] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-10-31 (repo master)
