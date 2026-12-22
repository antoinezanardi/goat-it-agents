# PLAT — nuxt module

## Environment and configuration

- **[PLAT-RUNTIME-OVERRIDABLE-KEYS-DECLARED] Runtime-overridable keys are declared** — Every setting the deployment changes without a rebuild is a declared runtime configuration key overridden by its matching environment variable, and no runtime configuration default reads a differently named process environment variable, which only works at build time.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1]
- **[PLAT-STRING-SETTINGS-DESTR-CASTING] String settings survive environment casting** — Boot validation rejects non-string values for string settings, because the runtime casts environment values to their natural type, and the environment documentation tells operators to quote numeric- or JSON-looking strings.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[PLAT-BUILD-RUNTIME-VALUES-CONSISTENT] Build-time values stay consistent at runtime** — Variables consumed at build time come from per-environment build arguments, and a variable also read at runtime is re-declared in the production stage from the same build argument so client and server agree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[PLAT-SECURE-DEFAULTS-CSP-RATE-LIMIT] Policy enforcement and rate limiting default on** — Runtime configuration defaults enforce the documented security policy: the content security policy is in enforce mode and rate limiting is enabled by default.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], project: @decision
- **[PLAT-IMAGE-SETS-SERVER-HOST-PORT] The image sets the host and port variables** — The image sets the host and port variables the server reads, and the port exposure, the container health check URL and the operations document use the same port value.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [4], [5], [6]

## Health probes

- **[PLAT-READINESS-CACHE-SINGLE-FLIGHT] Readiness cache and single flight** — When the readiness handler probes an upstream dependency, the readiness result, success or failure, is cached in-process for the documented TTL and concurrent cache misses share one in-flight upstream probe, bounding upstream calls to one per TTL per process.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision
- **[PLAT-READINESS-REFLECTS-OUTAGE-TTL] Readiness reflects an outage after the TTL** — When the readiness handler probes an upstream dependency, with that dependency unavailable, readiness returns 503 within the cache TTL plus one probe timeout after the last successful probe, and returns 200 again within the same delay after recovery.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [7]
- **[PLAT-READINESS-SINGLE-KEYLESS-PROBE] Readiness makes one keyless upstream probe** — When the readiness handler probes an upstream dependency, it performs one upstream health request with the documented short timeout, no retry and no upstream credential, and answers `200` ready or `503` not ready without upstream status, URL, body or error text.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], project: @decision

## Lifecycle and shutdown

- **[PLAT-SHUTDOWN-SLOW-REQUESTS-COMPLETE] Slow requests complete during a stop** — Stopping the container during a slow server-rendered page or proxied API request lets the response complete, accepts no new connection and ends the process with exit code 0 before the shutdown timeout.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [8], [5]

## Sources

[1] Nuxt — Runtime Config — https://nuxt.com/docs/4.x/guide/going-further/runtime-config — fetched 2026-10-31 (library nuxt 4.6)
[2] The Twelve-Factor App — V. Build, release, run — https://12factor.net/build-release-run — fetched 2026-10-31 (last updated 2017)
[3] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-10-31 (last updated 2017)
[4] Docker — Dockerfile reference — https://docs.docker.com/reference/dockerfile/ — fetched 2026-10-31 (current; `--start-interval` requires Engine 25.0+)
[5] Nitro — Node.js runtime (node_server preset) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/2.deploy/10.runtimes/1.node.md — fetched 2026-10-31 (library nitropack 2.13)
[6] The Twelve-Factor App — VII. Port binding — https://12factor.net/port-binding — fetched 2026-10-31 (last updated 2017)
[7] Kubernetes — Liveness, Readiness, and Startup Probes — https://kubernetes.io/docs/concepts/workloads/pods/probes/ — fetched 2026-10-31 (Kubernetes docs v1.37)
[8] The Twelve-Factor App — IX. Disposability — https://12factor.net/disposability — fetched 2026-10-31 (last updated 2017)
