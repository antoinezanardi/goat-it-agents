# REL — web-ui module

## Limits at boundaries

- **[REL-SESSION-COLLECTIONS-CAPPED] Session-growing collections are capped** — Every client collection that grows during a session (for example a buffer, a history or an identifier list) has a named maximum enforced on insert, so a long session cannot grow requests or state without bound.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2]

## Sources

[1] Google SRE Book, Ch. 22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (2017)
[2] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-10-31 (repo master)
