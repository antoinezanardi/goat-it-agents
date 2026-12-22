# REL — nuxt module

## Timeouts & end-to-end budget

- **[REL-ASYNC-DATA-EXPLICIT-TIMEOUT] Data-fetching composables set a timeout** — Every network fetch made through the Nuxt data-fetching composables passes an explicit timeout, because the option defaults to no timeout and its expiry aborts the handler signal (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2]
- **[REL-SSR-FETCHES-BOUNDED] SSR fetches are bounded by the client budget** — Data fetched during server-side rendering runs under a timeout no longer than the client budget, so a slow upstream cannot hold a rendered document beyond that budget, because Nuxt waits for server-side data handlers before rendering (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [3]

## Cancellation & latest-wins

- **[REL-ASYNC-DATA-HONOURS-SIGNAL] Data-fetching handlers honour the signal** — Every Nuxt data-fetching handler forwards the signal it receives to its fetch or its own work, so cancel-dedupe, clearing and timeout abort the request, and a re-triggerable keyed fetch chooses its dedupe mode deliberately and never treats retained data as fresh after it is re-enabled (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]

## Sources

[1] Nuxt 4.x — useAsyncData API — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6, docs v4.6)
[2] Nuxt 4.x — useFetch API — https://nuxt.com/docs/4.x/api/composables/use-fetch — fetched 2026-10-31 (nuxt 4.6, docs v4.6)
[3] Google SRE Book, Ch. 22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (2017)
