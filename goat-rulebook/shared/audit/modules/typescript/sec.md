# SEC — typescript module

## Input validation and injection

- **[SEC-XSS-NO-STRING-EVALUATED-CODE] No string-evaluated code** — `eval`, `new Function`, string-form timers and data bound to inline event-handler attributes are absent from production code.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [3], [4]

## Sources

[1] OWASP Nodejs Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html — fetched 2026-10-31 (current)
[2] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] OWASP Top 10 A05:2025 Injection — https://owasp.org/Top10/2025/A05_2025-Injection/ — fetched 2026-10-31 (2025 release)
[4] Vue.js Security guide — https://vuejs.org/guide/best-practices/security — fetched 2026-10-31 (current docs; vue 3.5)
