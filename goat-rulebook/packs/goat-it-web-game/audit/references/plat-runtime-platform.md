# PLAT — Runtime platform (containers, config, deployment)

Runtime platform of the Goat It Web Game: the multi-stage container image that turns the Nuxt 4 SSR app into a Nitro `node-server` image, build-time secret handling and image vulnerability scanning, twelve-factor runtime configuration (`runtimeConfig`, `NUXT_*` variables, boot validation, toolchain versions), process lifecycle and graceful shutdown, the liveness and readiness probe design and the container health check, how images are tagged and run on the VPS (multi-arch images, broker deployment via `antoinezanardi/goat-it-infra`, single container), and the contract the external reverse proxy must honour.

The professional bar is a minimal, non-root, reproducible image that holds no secret, boots only from valid configuration, drains requests on stop, exposes dependency-free liveness and bounded readiness probes, and runs pinned and least-privileged behind a documented proxy.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** workflow hardening, required checks, deploy credentials, digest promotion → CICD · uptime monitors, runbooks, rollback procedure, post-deploy verification → OPS · SBOM, provenance attestations, dependency audits, Renovate → SUP · app-level security headers (HSTS, CSP), rate-limit keying, secrets in the built bundle → SEC · upstream timeouts and retries inside the app → REL. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Environment and configuration](#1-environment-and-configuration)
- [2. Health probes](#2-health-probes)
- [3. Dockerfile and image](#3-dockerfile-and-image)
- [4. Runtime deployment](#4-runtime-deployment)
- [5. Lifecycle and shutdown](#5-lifecycle-and-shutdown)
- [Sources](#sources)

## 1. Environment and configuration

- **[PLAT-NODE-SUPPORTS-NATIVE-SQLITE] Node supports the native SQLite connector** — When the content module selects the native SQLite connector, the runtime image's Node version provides the built-in SQLite module that connector requires (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `Dockerfile` · Src: [1]
- **[PLAT-SECURE-DEFAULTS-CSP-RATE-LIMIT] Policy enforcement and rate limiting default on** — Runtime config defaults keep the content security policy in enforce mode and rate limiting enabled.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `envs/.env.example` · Src: [7]
- **[PLAT-IMAGE-SETS-SERVER-HOST-PORT] The image sets the host and port variables** — The image sets the host and port variables the server reads, and the port exposure, the container health check URL and the operations document use the same port value (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile`, `docs/operations.md` · Src: [8], [9], [10]

## 2. Health probes

- **[PLAT-READINESS-CACHE-SINGLE-FLIGHT] Readiness cache and single flight** — The readiness result, success or failure, is cached in-process for the documented TTL and concurrent cache misses share one in-flight upstream probe, bounding upstream calls to one per TTL per process.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/routes/readyz/**` · Src: [2], project: docs/operations.md
- **[PLAT-READINESS-REFLECTS-OUTAGE-TTL] Readiness reflects an outage after the TTL** — With the upstream API stopped, readiness returns 503 within the cache TTL plus one probe timeout after the last successful probe, and returns 200 again within the same delay after recovery.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [2]
- **[PLAT-READINESS-SINGLE-KEYLESS-PROBE] Readiness makes one keyless upstream probe** — The readiness handler performs one upstream health request with the documented short timeout, no retry and no upstream API key, and answers `200` ready or `503` not ready without upstream status, URL, body or error text.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/routes/readyz/**` · Src: [2], project: docs/operations.md

## 3. Dockerfile and image

- **[PLAT-FINAL-IMAGE-BUILD-OUTPUT-ONLY] The final image holds only the build output** — The final stage copies only the build output from the build stage: it holds no dependency install and no application-root dependency directory.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [3], [4], [5]

## 4. Runtime deployment

- **[PLAT-BASE-IMAGE-EOL-SCAN] The image passes the end-of-life scan** — The end-of-life scan of the image passes: the runtime major and the base distribution release of the runtime base are supported, and the image is rebuilt from a freshly pulled base within the documented rebuild cadence.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [3], [6], project: docs/operations.md

## 5. Lifecycle and shutdown

- **[PLAT-SHUTDOWN-SLOW-REQUESTS-COMPLETE] Slow requests complete during a stop** — Stopping the container during a slow server-rendered page or proxied API request lets the response complete, accepts no new connection and ends the process with exit code 0 before the shutdown timeout.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [11], [9]

## Sources

[1] Nuxt Content — Configuration — https://content.nuxt.com/docs/getting-started/configuration — fetched 2026-10-31 (library @nuxt/content 3.16)
[2] Kubernetes — Liveness, Readiness, and Startup Probes — https://kubernetes.io/docs/concepts/workloads/pods/probes/ — fetched 2026-10-31 (Kubernetes docs v1.37)
[3] Docker — Building best practices — https://docs.docker.com/build/building/best-practices/ — fetched 2026-10-31 (undated)
[4] nodejs/docker-node — Docker and Node.js Best Practices — https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md — fetched 2026-10-31 (main branch)
[5] Snyk — 10 best practices to containerize Node.js web applications with Docker — https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/ — fetched 2026-10-31 (2022-09-14)
[6] Trivy — trivy image CLI reference — https://trivy.dev/latest/docs/references/configuration/cli/trivy_image/ — fetched 2026-10-31 (v0.67 docs)
[7] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-10-31 (last updated 2017)
[8] Docker — Dockerfile reference — https://docs.docker.com/reference/dockerfile/ — fetched 2026-10-31 (current; `--start-interval` requires Engine 25.0+)
[9] Nitro — Node.js runtime (node_server preset) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/2.deploy/10.runtimes/1.node.md — fetched 2026-10-31 (library nitropack 2.13)
[10] The Twelve-Factor App — VII. Port binding — https://12factor.net/port-binding — fetched 2026-10-31 (last updated 2017)
[11] The Twelve-Factor App — IX. Disposability — https://12factor.net/disposability — fetched 2026-10-31 (last updated 2017)
