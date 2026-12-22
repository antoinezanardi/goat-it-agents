# REL — zod module

## Limits at boundaries

- **[REL-RESPONSE-ARRAYS-BOUNDED] Response arrays are bounded** — Schemas that parse responses from another service bound every array, top-level and nested, with a named maximum (reusing the constants of the owning contract), so an oversized response fails validation instead of flooding the consumer.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]

## Upstream contract compatibility

- **[REL-UNKNOWN-KEY-POLICY-DELIBERATE] The unknown-key policy is deliberate per boundary** — Each schema boundary chooses its unknown-key policy on purpose (strip, reject or pass through, with an extension keeping the base policy), and schemas extending a strict contract accept exactly the keys their producer emits (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[REL-NO-SILENT-FALLBACKS-TRANSPORTED-DATA] Transported data has no silent fallbacks** — Schemas that parse request bodies, queries or data received from another service never use a silent fallback, which returns a default instead of failing and hides contract drift; fallbacks are reserved for persisted client preferences (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2]

## Sources

[1] Zod — Defining schemas (objects, `.extend()`, `.catch()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (docs v4.6, library zod 4.6)
[2] Zod — API (coercion, stringbool, catch) — https://github.com/colinhacks/zod/blob/v4.6.7/packages/docs/content/api.mdx — fetched 2026-10-31 (zod 4.6)
