# SEC — nuxt module

## Secrets and configuration

- **[SEC-SECRETS-SERVER-ONLY-CONFIG] Server-only secrets in private configuration** — Every secret and upstream connection value lives in private runtime configuration; the public runtime configuration holds only non-secret values, and no secret is read from a public-prefixed variable or a client-imported constant.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [1], [2], project: @decision
- **[SEC-SECRETS-PAYLOAD-FREE-SERVER-DATA] Payload free of server-only data** — The SSR payload and shared state values contain no private runtime configuration, upstream URL, request headers or raw upstream error bodies.
  Evidence: `artifact` · Diff: ✗ · Severity: high · Src: [1], [2]

## XSS and injection

- **[SEC-XSS-NO-VHTML-UNTRUSTED] No raw HTML rendering of untrusted data** — No raw-HTML rendering directive or HTML property binding receives an untrusted value (upstream API data, route or query values, cookie or storage values, parameterised locale messages, content data); any remaining use renders a compile-time constant or server-sanitized HTML (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], [4], [5]
- **[SEC-XSS-CONSTRAINED-STYLE-BINDINGS] Constrained style bindings** — Style bindings use fixed property names; no API or user string is bound as a whole CSS declaration or rendered inside a style element (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3]
- **[SEC-XSS-SSR-PAYLOAD-ESCAPING] SSR payload escaping** — With upstream or stored text containing script-closing sequences, HTML comment openers and U+2028/U+2029, the rendered HTML and the hydration payload keep the text escaped: no markup breakout and no script execution.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5], [6]
- **[SEC-XSS-NO-RUNTIME-TEMPLATE-COMPILATION] No runtime template compilation** — No runtime template compilation occurs: no template is built from data, the template compiler is not bundled into the client, no dynamic component is fed an API or user string, and Vue is never mounted on server-rendered user content (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3]

## Sources

[1] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html — fetched 2026-10-31 (current)
[2] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md — fetched 2026-10-31 (ASVS 5.0.0)
[3] Vue.js Security guide — https://vuejs.org/guide/best-practices/security — fetched 2026-10-31 (current docs; vue 3.5)
[4] OWASP Cross Site Scripting Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html — fetched 2026-10-31 (current)
[5] OWASP ASVS 5.0 V1 Encoding and Sanitization — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md — fetched 2026-10-31 (ASVS 5.0.0)
[6] OWASP ASVS 5.0 V3 Web Frontend Security — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md — fetched 2026-10-31 (ASVS 5.0.0)
