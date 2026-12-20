# PLAT — Runtime platform (containers, config, deployment)

Runtime platform of the Goat It Web Game: the multi-stage container image that turns the Nuxt 4 SSR app into a Nitro `node-server` image, build-time secret handling and image vulnerability scanning, twelve-factor runtime configuration (`runtimeConfig`, `NUXT_*` variables, boot validation, toolchain versions), process lifecycle and graceful shutdown, the liveness and readiness probe design and the container health check, how images are tagged and run on the VPS (multi-arch images, SSH deploy, single container), and the contract the external reverse proxy must honour.

The professional bar is a minimal, non-root, reproducible image that holds no secret, boots only from valid configuration, drains requests on stop, exposes dependency-free liveness and bounded readiness probes, and runs pinned and least-privileged behind a documented proxy. Platinum aims (section 8) add hardening and boot-time targets beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** workflow hardening, required checks, deploy credentials, digest promotion → CICD · uptime monitors, runbooks, rollback procedure, post-deploy verification → OPS · SBOM, provenance attestations, dependency audits, Renovate → SUP · app-level security headers (HSTS, CSP), rate-limit keying, secrets in the built bundle → SEC · upstream timeouts and retries inside the app → REL. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Dockerfile and image](#1-dockerfile-and-image)
- [2. Build secrets and image scanning](#2-build-secrets-and-image-scanning)
- [3. Twelve-factor configuration](#3-twelve-factor-configuration)
- [4. Lifecycle and shutdown](#4-lifecycle-and-shutdown)
- [5. Health probes](#5-health-probes)
- [6. Runtime deployment](#6-runtime-deployment)
- [7. Reverse-proxy contract](#7-reverse-proxy-contract)
- [8. Platinum aims](#8-platinum-aims)
- [Sources](#sources)

## 1. Dockerfile and image

- **[PLAT-BASE-IMAGES-PINNED-DIGEST] Base images pinned by tag and digest** — Every stage base image is referenced by an exact version tag plus content digest; no stage uses `latest`, a variant-only tag or an untagged image.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [1], [6]
- **[PLAT-PRODUCTION-STAGE-OUTPUT-ONLY] Production stage ships only the build output** — The final stage starts from a minimal runtime base and copies only the build output from the build stage: it holds no dependency install, no source tree, no application-root dependency directory and no compiler toolchain.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [1], [5], [7]
- **[PLAT-PLATFORM-IMAGES-BOOT] Every published platform image boots** — For each platform of the published manifest list, running the image on that platform starts the server and the liveness endpoint returns 200, and any native binary in the server output matches the target architecture and libc, because the build stage runs on the build platform.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [5], [7], [19]
- **[PLAT-NON-ROOT-OWNS-FILES] Non-root user owns the app files** — The last user of the final stage is the non-root `node` user and every file copied into that stage is explicitly owned by that user, because the default owner is UID/GID 0.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [3], [4], [5], [6]
- **[PLAT-DOCKERIGNORE-COMPLETE] Complete build-context ignore file** — The Docker build-context ignore file excludes version control, dependency directories, build output, coverage, tests, docs, CI configuration, the Dockerfile, environment files and, whenever such files can exist, package-registry credentials and key material, so no copy step can pull secrets or local artefacts into a layer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.dockerignore` · Src: [1], [7]
- **[PLAT-CACHE-FRIENDLY-LAYER-ORDER] Cache-friendly layer order** — Dependency manifests and only the files the install step needs are copied before the dependency install; application sources are copied after it, so a source-only change does not invalidate the install layer.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile` · Src: [1], [7]
- **[PLAT-NODE-ENV-PRODUCTION-RUNTIME] Production environment value set at runtime** — The final stage sets the production environment value, because Nuxt requires it at runtime and not only at build time.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile` · Src: [5], [7], [13]
- **[PLAT-EXEC-FORM-CMD-DIRECT] Exec-form start command without wrapper** — The final start instruction is an exec-form array that starts Node directly on the server entry point, with no shell form and no package-manager indirection, so the stop signal reaches Node.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile` · Src: [1], [5], [6], [7]
- **[PLAT-INIT-PROCESS-STOP-SIGNAL] Init process and stop signal declared** — Node does not run as an unguarded PID 1: the image uses an init entrypoint or the documented run configuration enables an init process, and the stop signal is SIGTERM, set explicitly or documented as the default.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile`, `docs/operations.md` · Src: [4], [5], [7]
- **[PLAT-DOCKERFILE-LINT-CLEAN] Dockerfile lint clean** — The Dockerfile linter exits 0 at warning threshold and every inline ignore carries a written justification.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [6]

## 2. Build secrets and image scanning

- **[PLAT-NO-CREDENTIAL-ARG-ENV] No credential in build arguments or environment** — No build argument or environment instruction of any stage carries a token, key or password, only non-secret build values; a build step that needs a credential reads it from a required build secret mount.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `Dockerfile`, `.github/workflows/deploy-*.yml` · Src: [2], [4], [6]
- **[PLAT-NO-SECRET-IMAGE-HISTORY] No secret in image history** — The untruncated image history contains no token, registry auth line, upstream game key value or key material.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [2], [7]
- **[PLAT-NO-SECRET-FILES-IMAGE] No secret files in the final image** — A filesystem search of the final image for environment files, package-registry credential files and key or certificate files returns nothing.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [7]
- **[PLAT-BLOCKING-IMAGE-SCAN] Blocking image vulnerability scan** — Every pushed image is scanned before deployment by a scanner that fails the build on high or critical vulnerabilities; unfixed findings are waived only through a scoped waiver, never filtered out by default, and the scanner is never left in a non-blocking mode.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/*.yml` · Src: [3], [16]
- **[PLAT-SCAN-WAIVERS-EXPIRE] Scan waivers are scoped and expire** — When an image scan exists, its step never continues on error, no blanket ignore file is used and each waiver names one finding with an expiry date and a statement.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/*.yml` · Src: [15]
- **[PLAT-BASE-IMAGE-NOT-EOL] Base image not end-of-life** — The end-of-life scan of the image passes: the Node major and the Alpine release of the runtime base are still supported, and the image is rebuilt from a freshly pulled base within the documented rebuild cadence.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [1], [16], project: docs/operations.md

## 3. Twelve-factor configuration

- **[PLAT-RUNTIME-OVERRIDABLE-KEYS-DECLARED] Runtime-overridable keys are declared** — Every setting the deployment changes without a rebuild is a declared runtime configuration key overridden by its matching environment variable, and no runtime configuration default reads a differently named process environment variable, which only works at build time (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [23]
- **[PLAT-STRING-SETTINGS-DESTR-CASTING] String settings survive environment casting** — Boot validation rejects non-string values for string settings, because the runtime casts environment values to their natural type and a numeric-looking string becomes a number, and the environment documentation tells operators to quote numeric- or JSON-looking strings (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/env/**`, `envs/.env.example` · Src: [23]
- **[PLAT-BOOT-VALIDATION-COVERS-ALL-KEYS] Boot validation covers every key outside dev** — Boot validation covers the whole runtime config whenever the server is not in dev mode, and no server code reads the process environment directly at request time.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/plugins/env-validation/**`, `server/utils/env/**`, `server/utils/runtime-config/**` · Src: [11]
- **[PLAT-INVALID-CONFIG-FAILS-FAST] Invalid config fails fast at boot** — Starting the production image with a missing or invalid required variable, for example an empty game key or a non-https upstream base URL, exits non-zero within the documented boot-validation window and the log names the offending variable.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [9], [11], project: docs/operations.md
- **[PLAT-ENV-EXAMPLE-PARITY-MARKERS] Env example parity and build/runtime markers** — The environment example file lists every `NUXT_*` variable the app or build reads, each runtime config key and each Docker build argument, with a placeholder, marks each as build-time or runtime and lists no stale variable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `envs/.env.example`, `nuxt.config.ts`, `Dockerfile` · Src: [11], [17]
- **[PLAT-SECURE-CONFIG-DEFAULTS] Secure configuration defaults** — Runtime config defaults ship no credential, keep proxy trust off, the content security policy in enforce mode and rate limiting enabled, and no file disables TLS certificate verification.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts`, `envs/.env.example` · Src: [11]
- **[PLAT-BUILD-RUNTIME-VALUES-CONSISTENT] Build-time values consistent at runtime** — Variables consumed at build time come from per-environment build arguments, and a variable also read at runtime is re-declared in the production stage from the same build argument so client and server agree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile`, `.github/workflows/deploy-*.yml` · Src: [17], project: docs/operations.md
- **[PLAT-SINGLE-NODE-PNPM-SOURCE] One Node and pnpm version source** — The Node version file, the package engine constraint, every Dockerfile Node base tag and the CI Node setup resolve to the same exact Node version, and the pnpm version installed in the Dockerfile equals the package manager declaration.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/node/.node-version`, `package.json`, `Dockerfile`, `.github/actions/install-project/**` · Src: [1], [5]
- **[PLAT-NODE-SUPPORTS-NATIVE-SQLITE] Node supports the native SQLite connector** — When the content module selects the native SQLite connector, the runtime image's Node version provides the built-in SQLite module that connector requires (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `Dockerfile` · Src: [24]
- **[PLAT-PORT-BINDING-FROM-ENV] Port binding from the environment** — The image sets the host and port variables Nitro reads, and the port exposure, the container health check URL and the operations doc use the same port value (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile`, `docs/operations.md` · Src: [4], [12], [22]

## 4. Lifecycle and shutdown

- **[PLAT-GRACEFUL-SHUTDOWN-ENABLED] Graceful shutdown left enabled** — No image, env file or doc disables Nitro graceful shutdown: the shutdown signals include SIGTERM and forced shutdown stays enabled (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile`, `envs/.env.example`, `docs/operations.md` · Src: [12], project: docs/operations.md
- **[PLAT-STOP-GRACE-EXCEEDS-SHUTDOWN] Host stop grace exceeds the Nitro shutdown timeout** — The staging and production container runtimes allow more time between SIGTERM and SIGKILL than the Nitro shutdown timeout, never only the container engine's default stop timeout (verified: nitropack 2.13).
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [9], [12], project: docs/operations.md
- **[PLAT-SIGTERM-DRAINS-IN-FLIGHT] SIGTERM drains in-flight requests** — Stopping the container during a slow SSR page or proxied API request lets the response complete, accepts no new connection and ends the process with exit code 0 before the shutdown timeout.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [9], [12]
- **[PLAT-IN-PROCESS-STATE-SINGLE-INSTANCE] In-process state is single-instance safe** — The deployment runs exactly one app container per environment, or every in-process store (rate limiter, readiness cache) is replaced by a shared store before scaling out.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/rate-limit/**`, `docs/security.md` · Src: [14], project: docs/security.md
- **[PLAT-HEAP-SIZED-TO-MEMORY-LIMIT] Heap sized to the container memory limit** — When the container has a memory limit, the Node maximum old-space size is set to the documented share of it, or the cgroup-aware default is verified under load without out-of-memory kills.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [3], [5], project: docs/operations.md
- **[PLAT-NO-WRITES-OUTSIDE-TMPFS] No runtime writes outside tmpfs** — With a read-only root filesystem and a tmpfs temporary directory, the production image boots and serves the documented routes for the documented soak duration without a read-only filesystem error; when the content module needs a writable SQLite file, its database path is a tmpfs path or in-memory (verified: @nuxt/content 3.16).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [14], [24], project: docs/operations.md

## 5. Health probes

- **[PLAT-LIVENESS-NO-DEPENDENCIES] Liveness never touches dependencies** — The liveness handler returns 200 with a static ok status without calling the upstream API, reading upstream state or awaiting I/O, so an upstream outage cannot fail liveness.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/routes/healthz/**` · Src: [8], project: docs/operations.md
- **[PLAT-READINESS-BOUNDED-UPSTREAM-PROBE] Readiness probes the upstream with a bounded call** — The readiness handler performs one upstream health request with the documented short timeout, no retry and no game key, and answers 200 ready or 503 not ready without upstream status, URL, body or error text.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/routes/readyz/**` · Src: [8], project: docs/operations.md
- **[PLAT-READINESS-CACHE-SINGLE-FLIGHT] Readiness cache and single flight** — The readiness result, success or failure, is cached in-process for the documented TTL and concurrent cache misses share one in-flight upstream probe, bounding upstream calls to one per TTL per process.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/routes/readyz/**` · Src: [8], project: docs/operations.md
- **[PLAT-READINESS-REFLECTS-OUTAGE-TTL] Readiness reflects an outage after the TTL** — With the upstream API stopped, readiness returns 503 within the cache TTL plus one probe timeout after the last successful probe, and returns 200 again within the same delay after recovery.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [8]
- **[PLAT-PROBES-UNCACHEABLE-STATUS-ONLY] Probe responses are uncacheable status signals** — Both probes answer only 200 or 503, with no redirect, no 401 and no 200 carrying an error body, and send a no-store cache directive.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/routes/**` · Src: [4], [8], project: docs/operations.md
- **[PLAT-PROBES-BYPASS-RATE-LIMITER] Probes bypass the rate limiter** — The rate limiter matches only the proxied API routes, so a burst of requests on the probe endpoints never returns 429.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/middleware/**` · Src: [8], project: docs/operations.md
- **[PLAT-HEALTHCHECK-TARGETS-LIVENESS] Container health check targets liveness** — The final stage health check performs a real GET on the liveness endpoint of the configured port, never the readiness endpoint, with a tool present in the runtime image; its timeout is lower than its interval, and its retry count and start period follow the documented health-check policy, the start period covering the measured cold-boot time.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile` · Src: [4], [8], project: docs/operations.md

## 6. Runtime deployment

- **[PLAT-IMMUTABLE-RELEASE-TAGS] Immutable release tags** — Each production release pushes an immutable version tag next to any moving tag, and staging images also receive a unique, never reused tag.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `.github/workflows/docker-build-and-push.yml` · Src: [17]
- **[PLAT-HOSTS-RUN-PINNED-IMAGE] Hosts run a pinned image** — The staging and production update scripts pull and run a version tag or digest, never only a moving tag, so the running image is identifiable and can be redeployed.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17]
- **[PLAT-MULTI-ARCH-MANIFEST-MATCHES-HOSTS] Multi-arch manifest matches the hosts** — The manifest inspection of every pushed tag lists every platform manifest of the documented platform set, including the architecture of each deployment host.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [19], project: docs/operations.md
- **[PLAT-STAGING-PRODUCTION-BUILD-PARITY] Staging and production build parity** — Staging and production images are built from the same Dockerfile target with the same build-argument names and platforms; only values differ.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml` · Src: [18]
- **[PLAT-CONTAINER-SUPERVISION-DOCUMENTED] Container supervision documented** — The restart policy, stop grace period, environment injection and published port of the staging and production containers are versioned in the repository or documented with the external file they live in.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [9]
- **[PLAT-LEAST-PRIVILEGE-RUNTIME] Least privilege at runtime** — The production container runs with all capabilities dropped and no-new-privileges enabled, and never in privileged mode.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [3]
- **[PLAT-CONTAINER-RESOURCE-LIMITS] Container resource limits** — The production container has memory, CPU and process-count limits.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [3], [5]
- **[PLAT-NO-DOCKER-SOCKET-EXPOSURE] No Docker socket exposure** — No compose file, deploy script or workflow mounts the Docker socket into a container.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `docker/**`, `.github/**` · Src: [3]

## 7. Reverse-proxy contract

- **[PLAT-TLS-TERMINATES-AT-PROXY] TLS terminates at the proxy** — No image, env file or deploy configuration enables Nitro's in-process HTTPS, which is meant for testing behind a TLS-terminating reverse proxy (verified: nitropack 2.13).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile`, `envs/.env.example` · Src: [12], [13]
- **[PLAT-HTTP-REDIRECTS-TO-HTTPS] HTTP redirects to HTTPS** — Requests to the production and staging hosts over plain HTTP answer 301 or 308 with an `https://` location.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [20]
- **[PLAT-HOST-SCHEME-FORWARDED] Host and scheme forwarded** — The reverse proxy forwards the original host and scheme to the app, so Nuxt emits `https://` absolute URLs for the public hostname.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [20]
- **[PLAT-PROXY-BODY-TIMEOUTS-FIT] Proxy body size and timeouts fit the app** — The proxy sets its maximum body size explicitly at or above the app's documented request body limit, a read timeout above the worst-case SSR plus upstream latency, and a short connect timeout.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [20], [21], project: docs/security.md
- **[PLAT-PROXY-CONTRACT-DOCUMENTED] Proxy contract documented** — A repository doc lists every directive the external proxy must apply (TLS, HTTP redirect, forwarded headers, body size, timeouts, upstream port) or an audited copy of the configuration is versioned, so production drift is detectable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md`, `docs/security.md` · Src: [20]

## 8. Platinum aims

- **[PLAT-READ-ONLY-ROOT-FS-ENFORCED] Read-only root filesystem enforced in deployment** — The production container configuration runs with a read-only root filesystem and a tmpfs temporary directory, so the image cannot be modified at runtime.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Src: [3]
- **[PLAT-COLD-BOOT-TIME-MEASURED] Cold-boot time measured and budgeted** — Cold-boot time is measured per release and recorded against the documented budget, so the health-check start period stays justified.
  Evidence: `runtime` · Diff: ✗ · Target: reach · Severity: low · Src: [4], [8], project: docs/operations.md

## Sources

[1] Docker — Building best practices — https://docs.docker.com/build/building/best-practices/ — fetched 2026-10-31 (undated)
[2] Docker — Build secrets — https://docs.docker.com/build/building/secrets/ — fetched 2026-10-31 (undated)
[3] OWASP — Docker Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html — fetched 2026-10-31 (rolling content)
[4] Docker — Dockerfile reference — https://docs.docker.com/reference/dockerfile/ — fetched 2026-10-31 (current; `--start-interval` requires Engine 25.0+)
[5] nodejs/docker-node — Docker and Node.js Best Practices — https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md — fetched 2026-10-31 (main branch)
[6] Hadolint — Rules — https://github.com/hadolint/hadolint#rules — fetched 2026-10-31 (master, DL3000–DL4006)
[7] Snyk — 10 best practices to containerize Node.js web applications with Docker — https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/ — fetched 2026-10-31 (2022-09-14)
[8] Kubernetes — Liveness, Readiness, and Startup Probes — https://kubernetes.io/docs/concepts/workloads/pods/probes/ — fetched 2026-10-31 (Kubernetes docs v1.37)
[9] The Twelve-Factor App — IX. Disposability — https://12factor.net/disposability — fetched 2026-10-31 (last updated 2017)
[11] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-10-31 (last updated 2017)
[12] Nitro — Node.js runtime (node_server preset) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/2.deploy/10.runtimes/1.node.md — fetched 2026-10-31 (library nitropack 2.13)
[13] Nuxt — Deployment — https://nuxt.com/docs/4.x/getting-started/deployment — fetched 2026-10-31 (Nuxt 4.x docs)
[14] The Twelve-Factor App — VI. Processes — https://12factor.net/processes — fetched 2026-10-31 (last updated 2017)
[15] Trivy — Filtering — https://trivy.dev/latest/docs/configuration/filtering/ — fetched 2026-10-31 (v0.67 docs)
[16] Trivy — trivy image CLI reference — https://trivy.dev/latest/docs/references/configuration/cli/trivy_image/ — fetched 2026-10-31 (v0.67 docs)
[17] The Twelve-Factor App — V. Build, release, run — https://12factor.net/build-release-run — fetched 2026-10-31 (last updated 2017)
[18] The Twelve-Factor App — X. Dev/prod parity — https://12factor.net/dev-prod-parity — fetched 2026-10-31 (last updated 2017)
[19] Docker — Multi-platform builds — https://docs.docker.com/build/building/multi-platform/ — fetched 2026-10-31 (undated)
[20] nginx — Module ngx_http_proxy_module — https://nginx.org/en/docs/http/ngx_http_proxy_module.html — fetched 2026-10-31 (nginx 1.29)
[21] nginx — Module ngx_http_core_module — https://nginx.org/en/docs/http/ngx_http_core_module.html — fetched 2026-10-31 (current; `client_max_body_size` default 1m)
[22] The Twelve-Factor App — VII. Port binding — https://12factor.net/port-binding — fetched 2026-10-31 (last updated 2017)
[23] Nuxt — Runtime Config — https://nuxt.com/docs/4.x/guide/going-further/runtime-config — fetched 2026-10-31 (library nuxt 4.6)
[24] Nuxt Content — Configuration — https://content.nuxt.com/docs/getting-started/configuration — fetched 2026-10-31 (library @nuxt/content 3.16)
