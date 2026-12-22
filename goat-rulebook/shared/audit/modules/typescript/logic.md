# LOGIC — typescript module

## Conformance to rules, specs and changelog claims

- **[LOGIC-DOMAIN-CONTRACT-MATCHES-CODE] Documented domain contract matches the code** — The documented domain contract (states, rules and values) equals the implementation, and a change to any of its documented values updates the documentation in the same change.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: project: @decision
- **[LOGIC-DOCUMENTED-ABSENCES-CONFIRMED] Documented absences are real absences** — A limitation the domain documentation records as not implemented is absent from the implementation; no undocumented partial or alternate implementation exists.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: project: @decision

## Client/server agreement

- **[LOGIC-DOMAIN-VALUE-LISTS-SINGLE-SOURCE] Domain value lists have one source** — Every closed domain value set is defined once, in the repository constants or in the contract package that owns it, and consumed everywhere else; no hand-written copy exists, and the sets match the documented lists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision

## Sources

[1] Zod — Defining schemas — https://zod.dev/api — fetched 2026-10-31 (zod v4.6 docs)
