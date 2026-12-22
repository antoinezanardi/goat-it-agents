# LOGIC — web-ui module

## Async ordering and races

- **[LOGIC-NO-DOUBLE-SUBMIT-ACTIONS] No double submit on user actions** — Every user action that triggers a mutation, restart or refetch exposes a pending state that disables its control, so two rapid activations produce one effective operation.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2]

## Persisted-state evolution

- **[LOGIC-PERSISTED-READS-NEVER-THROW] Persisted client reads never throw** — Every persisted client value (cookie or browser storage) is read as untrusted input and validated before use, so malformed, truncated or wrongly typed values produce defaults and never throw during server rendering, hydration or store setup.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3]
- **[LOGIC-INVALID-FIELDS-REPAIRED-INDIVIDUALLY] Invalid fields are repaired one by one** — The persisted-settings schema repairs each field independently, so one invalid field resets only that field; the repair is reported once and acknowledging it rewrites the normalized value to storage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3]
- **[LOGIC-PERSISTED-SHAPE-VERSIONING-POLICY] Persisted shapes are explicitly versioned** — Every persisted client object carries an explicit version field and is validated by a schema that discriminates on it, so every earlier version still parses and migrates to the current shape.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], project: @decision

## Sources

[1] Ch.22 — Addressing Cascading Failures (Google SRE Book) — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (Google SRE Book, 2017)
[2] Nuxt 4.x — Data Fetching — https://nuxt.com/docs/4.x/getting-started/data-fetching — fetched 2026-10-31 (Nuxt 4.x docs)
[3] Zod — Defining schemas — https://zod.dev/api — fetched 2026-10-31 (zod v4.6 docs)
