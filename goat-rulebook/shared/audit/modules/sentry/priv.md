# PRIV — sentry module

## Error monitoring

- **[PRIV-DATA-COLLECTION-RESTRICTIVE-EXPLICIT] Restrictive data collection set explicitly** — Every error-monitoring initialization in every runtime denies data at the source: it sets every data-collection category (user identity, cookies, headers, URL query parameters, request bodies, stack-frame variables and IP-derived data) to its most restrictive value before any event leaves, leaves none unset or on a permissive default and retains no legacy personal-data option; shared or per-runtime configuration that achieves this outcome is accepted (verified: Sentry JavaScript SDK 11).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [1], [2], [3], [4], [5], project: @decision
- **[PRIV-IP-HEADERS-DENIED-ON-REENABLE] IP-bearing names denied when collection is re-enabled** — When header, cookie or URL query-parameter collection is re-enabled, its deny list includes IP-bearing and proxy-forwarding names, because disabling user information does not stop an IP arriving through a forwarded header (verified: Sentry JavaScript SDK 11).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [5], [3]
- **[PRIV-NO-PII-REENABLING-INTEGRATION] No integration or API re-enables personal data** — No call or integration that re-enables personal data exists in application code: no explicit user identification (always sent), no request-data override that includes the IP, and no HTTP-client integration capturing cookies and headers of failed requests (verified: Sentry JavaScript SDK 11).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [5], [3]
- **[PRIV-NO-SESSION-REPLAY-OR-FEEDBACK] Session Replay and Feedback absent** — No session-replay or user-feedback capability is configured, because the data-collection setting does not govern replay masking or network capture (verified: Sentry JavaScript SDK 11).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [5], project: @decision
- **[PRIV-BREADCRUMBS-NO-CONSOLE-OR-QUERY] Breadcrumbs carry no console output or query strings** — Breadcrumbs of every runtime carry no console output and no query string in outgoing request URLs (verified: Sentry JavaScript SDK 11).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], project: @decision
- **[PRIV-BEFORE-SEND-ALLOW-LIST] Event filtering is an allow-list** — Outgoing monitoring events are rebuilt from an explicit allow-list of fields (exception, stack trace, query-free URL and transaction, environment, safe tags) instead of deleting selected fields from the SDK event, so a field added by a future SDK version cannot leave unreviewed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [6], project: @decision
- **[PRIV-SENTRY-EVENT-FIELDS-INVENTORIED] Sentry event fields inventoried** — The processing record lists the fields every error event still carries after the data-collection opt-outs (for example request URL scheme, host and path, client or device data derived from the User-Agent, referrer URL, stack traces, environment and documented tags) (verified: Sentry JavaScript SDK 11).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], project: @decision
- **[PRIV-SENTRY-PROJECT-NO-IP-GEO] Sentry project stops storing IPs and geo** — The monitoring project has IP-address storage disabled and a data-scrubbing rule removing derived geo data, since geo data is derived from the IP even when IP storage is off.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [6]
- **[PRIV-CAPTURED-EVENTS-NO-PERSONAL-DATA] Captured events carry no personal data** — A test error triggered on a deployed non-production environment produces a Sentry event with no IP address, cookies, headers, query string, request body or stack-frame variables.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [5]
- **[PRIV-SENTRY-RETENTION-MATCHES-POLICY] Sentry retention matches the policy** — The error retention of the Sentry plan equals the value stated in the processing record and in any published privacy policy.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [7], project: @decision
- **[PRIV-ERASURE-OPERABLE] Erasure is operable in Sentry and logs** — The rights procedure covers deleting Sentry issues and tag values, and states the log rotation window after which server and host log entries disappear.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [6], [8], project: @decision

## Third parties and transfers

- **[PRIV-SENTRY-DPA-ACCEPTED] Sentry DPA accepted and archived** — The current Sentry Data Processing Addendum is accepted for the organization and the acceptance evidence is stored.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [9]
- **[PRIV-SENTRY-REGION-MATCHES-TRANSFER] Sentry region matches the documented transfer** — The production Sentry ingest origin, visible in the DSN host and in any browser content security policy, matches the region recorded in the privacy decision record; a US-region host requires the DPF/SCC transfer to be documented, since the region cannot be changed after organization creation.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [10], [9], [11], project: @decision
- **[PRIV-EXAMPLE-DSN-REFLECTS-REGION] Example DSN reflects the chosen region** — The placeholder Sentry DSN in the environment example uses the ingest host of the region recorded in the privacy decision record, so new environments do not default to another region.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [10], project: @decision

## Sources

[1] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[2] OWASP — Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (fetched 2026-11-04)
[3] Sentry JavaScript SDK — v11 migration guide (`sendDefaultPii` replaced by `dataCollection`) — https://github.com/getsentry/sentry-javascript/blob/11.6.0/MIGRATION.md — fetched 2026-10-31 (SDK 11.6.0; installed @sentry/nuxt 11.9)
[4] Sentry — Options for Browser JavaScript — https://docs.sentry.io/platforms/javascript/configuration/options/ — fetched 2026-10-31 (@sentry/nuxt 11.x docs)
[5] Sentry — Data Collected for Browser JavaScript — https://docs.sentry.io/platforms/javascript/data-management/data-collected/ — fetched 2026-10-31 (@sentry/nuxt 11.x docs)
[6] Sentry — Server-Side Data Scrubbing — https://docs.sentry.io/security-legal-pii/scrubbing/server-side-scrubbing/ — fetched 2026-10-31 (accessed 2026-10-31)
[7] Sentry — Data Retention Periods — https://docs.sentry.io/security-legal-pii/security/data-retention-periods/ — fetched 2026-10-31 (accessed 2026-10-31)
[8] CNIL — Les durées de conservation des données — https://www.cnil.fr/fr/passer-laction/les-durees-de-conservation-des-donnees — fetched 2026-10-31 (2 April 2026)
[9] Sentry — Data Processing Addendum — https://sentry.io/legal/dpa/ — fetched 2026-10-31 (5.1.0, 29 May 2024)
[10] Sentry — Data Storage Location (US or EU) — https://docs.sentry.io/organization/data-storage-location/ — fetched 2026-10-31 (accessed 2026-10-31)
[11] European Commission — EU-US data transfers — https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/eu-us-data-transfers_en — fetched 2026-10-31 (DPF adequacy 10 July 2023)
