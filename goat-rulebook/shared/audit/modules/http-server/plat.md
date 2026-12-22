# PLAT — http-server module

## Environment and configuration

- **[PLAT-BOOT-ENV-SCHEMA-COVERS-VARIABLES] Boot validation covers every consumed variable** — The boot-time configuration validation declares every setting the application reads with a type, validation and either a documented default, the only fallback, or a fail-at-boot rule that always applies to secrets, applies outside development mode, and no server code reads the process environment around it at request time.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], [14], [15], [16], project: @decision
- **[PLAT-INVALID-CONFIG-FAILS-FAST-BOOT] Invalid configuration fails fast at boot** — Starting the shipped production image, or the production build when no image is shipped, with a missing or invalid required setting, for example an empty required secret or a non-HTTPS outbound base URL, exits non-zero within the documented boot-validation window and the log names the offending variable.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [2], [1], [5], project: @decision
- **[PLAT-ENV-TEMPLATE-MATCHES-SCHEMA-KEYS] Environment example matches the configuration keys** — The environment example lists every variable the application and its build read, including every container build argument, with the same name, shape and default as the configuration layer, a placeholder and its meaning, marks each as build-time or runtime, and every example variable is consumed by the configuration layer.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [3], [17], [18], project: @decision
- **[PLAT-ENV-FILE-SELECTION-RUNTIME-MODE] Environment file selection follows the runtime mode** — Each runtime mode loads only its documented environment file and production loads none, so a test or local file can never be loaded in production.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [1], project: @decision
- **[PLAT-SECURE-CONFIG-DEFAULTS] Configuration defaults are secure** — Configuration defaults ship no credential, keep proxy trust off and keep every documented security control enforced, configuration validation rejects any secret or key below its documented minimum length and aborts startup, and no file disables TLS certificate verification.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [13], [14], project: @decision

## Server bootstrap and runtime configuration

- **[PLAT-SERVER-BINDS-VALIDATED-HOST-PORT] Server binds the configured host and port** — The server binds the host and port taken from validated configuration, and the port exposure, container environment, health check and operations documentation use the same port value.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [4], [1], [8], [9], project: @decision

## Lifecycle and shutdown

- **[PLAT-GRACEFUL-SHUTDOWN-ENABLED] Graceful shutdown is enabled and documented** — Graceful shutdown handles `SIGTERM` and `SIGINT` by triggering the application shutdown lifecycle, so open dependency connections and resources close before the process exits, with a bounded forced shutdown; no image, environment file or document disables it, and the stop-grace contract is documented.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [5], [19], [9], project: @decision
- **[PLAT-SIGTERM-DRAINS-IN-FLIGHT] Termination drains in-flight requests** — Once shutdown begins the server accepts no new connection, settles every in-flight request (completing it or following the documented termination contract) within the documented stop grace and exits with code 0 before the shutdown timeout, proven on requests that were active when shutdown began.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5], [19], [24], [9], project: @decision
- **[PLAT-IN-PROCESS-STATE-SINGLE-INSTANCE] In-process state is safe for the deployed instance count** — The deployment runs exactly one application instance per environment, or every in-process store (for example a rate limiter or readiness cache) is replaced by a shared store before scaling out.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision

## Health probes

- **[PLAT-LIVENESS-NO-DEPENDENCIES] Liveness never touches dependencies** — The liveness handler returns a static success status without calling any dependency, reading dependency state or awaiting I/O, so a dependency outage cannot fail liveness.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], project: @decision
- **[PLAT-READINESS-BOUNDED-DEPENDENCY-PROBE] Readiness probes dependencies with bounded calls** — The readiness handler checks each documented required dependency, every check under an explicit documented short timeout and without retry, so readiness cannot hang on an unreachable dependency, and answers ready or unavailable.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], [23], project: @decision
- **[PLAT-PROBES-UNCACHEABLE-STATUS-ONLY] Probe responses are uncacheable status signals** — Every health probe signals its result only through `200` or `503`, with no redirect, no authentication challenge and no success carrying an error body, and every health endpoint and method sends `Cache-Control: no-store` from a single shared definition, so no client, proxy or intermediary caches or replays a health result.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], [7], [20], [21], [22], project: @decision
- **[PLAT-PROBES-BYPASS-RATE-LIMITER] Probes bypass the rate limiter** — Rate limiting never applies to the health probe endpoints, so a burst of probe requests never returns 429.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [7], project: @decision

## Reverse-proxy contract

- **[PLAT-TLS-TERMINATES-AT-PROXY] TLS terminates at the proxy** — No image, environment file or deploy configuration enables in-process HTTPS in the application server; TLS terminates at the reverse proxy or edge of the documented deployment model.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [10], project: @decision
- **[PLAT-HTTP-REDIRECTS-TO-HTTPS] HTTP redirects to HTTPS** — Requests to every public deployed host over plain HTTP answer 301 or 308 with an `https://` location.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [11]
- **[PLAT-HOST-SCHEME-FORWARDED] Original host and scheme are forwarded** — The reverse proxy or edge of the documented deployment model forwards the original host and scheme to the application, so every absolute URL it emits uses the public hostname over `https://`.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11]
- **[PLAT-PROXY-BODY-TIMEOUTS-FIT] Proxy body size and timeouts fit the application** — The proxy or edge of the documented deployment model sets its maximum body size explicitly at or above the application's documented request body limit, a read timeout above the worst-case response plus upstream latency, and a short connect timeout.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11], [12], project: @decision
- **[PLAT-PROXY-CONTRACT-DOCUMENTED] Proxy contract is documented** — A repository document lists every directive the external proxy or edge of the documented deployment model must apply (TLS, HTTP redirect, forwarded headers, body size, timeouts, upstream port), or an audited copy of the configuration is versioned, so production drift is detectable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], project: @decision

## Sources

[1] NestJS — Configuration — https://docs.nestjs.com/techniques/configuration — fetched 2026-11-04 (@nestjs/config 12.0.x installed)
[2] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-11-04 (last updated 2017)
[3] The Twelve-Factor App — V. Build, release, run — https://12factor.net/build-release-run — fetched 2026-11-04 (last updated 2017)
[4] The Twelve-Factor App — VII. Port binding — https://12factor.net/port-binding — fetched 2026-11-04 (last updated 2017)
[5] The Twelve-Factor App — IX. Disposability — https://12factor.net/disposability — fetched 2026-11-04 (last updated 2017)
[6] The Twelve-Factor App — VI. Processes — https://12factor.net/processes — fetched 2026-11-04 (last updated 2017)
[7] Kubernetes — Liveness, Readiness, and Startup Probes — https://kubernetes.io/docs/concepts/workloads/pods/probes/ — fetched 2026-10-31 (Kubernetes docs v1.37)
[8] Docker — Dockerfile reference — https://docs.docker.com/reference/dockerfile/ — fetched 2026-10-31 (current; `--start-interval` requires Engine 25.0+)
[9] Nitro — Node.js runtime (node_server preset) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/2.deploy/10.runtimes/1.node.md — fetched 2026-10-31 (library nitropack 2.13)
[10] Nuxt — Deployment — https://nuxt.com/docs/4.x/getting-started/deployment — fetched 2026-10-31 (Nuxt 4.x docs)
[11] nginx — Module ngx_http_proxy_module — https://nginx.org/en/docs/http/ngx_http_proxy_module.html — fetched 2026-10-31 (nginx 1.29)
[12] nginx — Module ngx_http_core_module — https://nginx.org/en/docs/http/ngx_http_core_module.html — fetched 2026-10-31 (current; `client_max_body_size` default 1m)
[13] OWASP Secrets Management Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (fetched 2026-11-04)
[14] NestJS Configuration — https://docs.nestjs.com/configuration (fetched 2026-11-04; NestJS 12 docs)
[15] Zod API Reference (objects, unknown keys, URL schema) — https://zod.dev/api (fetched 2026-11-04; zod 4.6.7)
[16] OWASP ASVS 5.0 V13 Configuration — https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md (fetched 2026-11-04; ASVS 5.0.0)
[17] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[18] Conventional Commits 1.0.0: https://www.conventionalcommits.org/en/v1.0.0/ (fetched 2026-11-04)
[19] NestJS — Lifecycle events — https://docs.nestjs.com/fundamentals/lifecycle-events — fetched 2026-11-04 (NestJS 12.3.x installed)
[20] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
[21] Prevent unnecessary network requests with the HTTP Cache (web.dev): https://web.dev/articles/http-cache (fetched 2026-11-04)
[22] NestJS — Controllers: https://docs.nestjs.com/controllers (fetched 2026-11-04)
[23] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[24] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
