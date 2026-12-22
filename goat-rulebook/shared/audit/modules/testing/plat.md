# PLAT — testing module

## Environment and configuration

- **[PLAT-TEST-ENV-NO-PRODUCTION-VALUES] Test environment contains no production values** — Every tracked test environment uses dedicated data stores and placeholder test credentials only and fixtures and generated payloads contain only synthetic data: no production value, real person or token.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [3]
- **[PLAT-ACCEPTANCE-DATABASE-PINNED-HEALTHCHECK-AWAITED] Acceptance database is pinned, health-checked and awaited** — When the acceptance suite uses a database service, that service pins its image to an exact tag, declares a bounded health check independent of any test-controlled failpoints the acceptance suite manipulates, and is awaited by CI before the suite runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4]

## Sources

[1] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-11-04 (last updated 2017)
[2] The Twelve-Factor App — X. Dev/prod parity — https://12factor.net/dev-prod-parity — fetched 2026-11-04 (last updated 2017)
[3] GDPR.eu — GDPR checklist for data controllers: https://gdpr.eu/checklist/ (fetched 2026-11-04)
[4] Docker Compose — Services top-level element (healthcheck) — https://docs.docker.com/reference/compose-file/services/ — fetched 2026-11-04 (Compose Specification)
