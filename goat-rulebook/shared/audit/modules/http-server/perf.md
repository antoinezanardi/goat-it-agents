# PERF — http-server module

## Caching & delivery

- **[PERF-VARYING-RESPONSES-EXPLICIT-CACHE-POLICY] Varying responses declare an explicit cache policy** — Every response that varies by request headers or identity declares an explicit cache policy and the documented `Vary` fields (`Vary` alone never satisfies this check): API, health and authenticated responses use `no-store`, and other varying responses follow the documented document and static-asset caching rules.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [5], project: @decision
- **[PERF-CACHING-DOCUMENTED-BEFORE-INTRODUCTION] Caching is documented before it is introduced** — Static-asset and document caching is documented with its variance keys before it is introduced; dynamic server responses are never cached.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision
- **[PERF-IMMUTABLE-VERSIONED-URLS-ONLY] Immutable only for versioned URLs** — Every path served as immutable or long-lived changes its URL whenever its content changes; a stable URL keeps revalidated caching.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [6]
- **[PERF-COMPRESSED-RESPONSES-SERVED] Compressed responses served** — Production responses with compressible text types (for example JSON, HTML, JS, CSS, SVG) carry `Content-Encoding: br` (gzip fallback) with `Vary: Accept-Encoding`.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [3]
- **[PERF-MULTIPLEXED-PROTOCOL] Multiplexed protocol** — Production serves every response over HTTP/2 or HTTP/3, as shown by the client's protocol report or the `Alt-Svc` header.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3]

## Server performance

- **[PERF-TTFB-BUDGET-P75] Server response time budget** — Production p75 server response time (TTFB) of every documented measured page and endpoint is at most 800 ms (0.8–1.8 s needs improvement, above 1.8 s is poor).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3], [4], project: @decision

## Sources

[1] Prevent unnecessary network requests with the HTTP Cache (web.dev): https://web.dev/articles/http-cache (fetched 2026-11-04)
[2] Nitro configuration (compressPublicAssets, publicAssets maxAge, serveStatic, timing, routeRules) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/3.config/0.index.md — fetched 2026-10-31 (nitropack 2.13.5)
[3] Optimize Time to First Byte — https://web.dev/articles/optimize-ttfb — fetched 2026-10-31 (last updated 2025-11-28)
[4] Optimize Largest Contentful Paint — https://web.dev/articles/optimize-lcp — fetched 2026-10-31 (last updated 2025-03-31)
[5] Fastify — Reply: https://fastify.dev/docs/latest/Reference/Reply/ (fetched 2026-11-04)
[6] NestJS — Controllers: https://docs.nestjs.com/controllers (fetched 2026-11-04)
