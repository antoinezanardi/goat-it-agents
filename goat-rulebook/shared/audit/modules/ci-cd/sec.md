# SEC — ci-cd module

## Secrets and configuration

- **[SEC-PRODUCTION-BUILD-SECRET-SCAN] Every production build runs the secret scan** — A secret scan of the built output runs after every production build, in CI and, when an image is built, inside the image build before any dependency pruning and before the final stage is assembled; a finding or a scan error fails the build without printing the detected value.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [3], project: @decision
- **[SEC-BUILT-OUTPUT-MONITORED-SECRET-ABSENCE] Built output contains no secret** — After a production build, the built output, including any client bundle, rendered HTML and payload, contains no value of any environment variable matching the documented secret-name patterns and no other documented secret value, client-delivered output contains no documented secret header or variable name, and the scan exits 0.
  Evidence: `artifact` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [1], [2], project: @decision

## Sources

[1] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (fetched 2026-11-04)
[2] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] Docker — Build secrets — https://docs.docker.com/build/building/secrets/ — fetched 2026-11-04 (undated)
