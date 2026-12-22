# PLAT — Runtime platform (containers, config, deployment)

Scope: the runtime platform of the API — container image construction and hygiene, build-secret handling and image scanning, container and compose configuration, environment-driven configuration and boot validation, toolchain alignment, build pipeline integrity, server bootstrap and lifecycle, and deployment runtime behavior.

The professional bar: the shipped image contains only compiled output and production dependencies, configuration is validated fail-fast at boot, no credential or local artifact reaches an image layer, and the deployed process identifies, stops and recovers deterministically.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** workflow definitions, required checks, deploy credentials, digest promotion → CICD · health checks at runtime, uptime monitors, runbooks, rollback procedure, post-deploy verification → OPS · shutdown/timeout semantics inside the app → REL · headers/rate limiting → SEC

## Contents

- [1. Toolchain and build pipeline](#1-toolchain-and-build-pipeline)
- [2. Server bootstrap and runtime configuration](#2-server-bootstrap-and-runtime-configuration)
- [3. Environment and configuration](#3-environment-and-configuration)
- [4. Dockerfile and image](#4-dockerfile-and-image)
- [5. Lifecycle and shutdown](#5-lifecycle-and-shutdown)
- [6. Container and compose configuration](#6-container-and-compose-configuration)
- [Sources](#sources)

## 1. Toolchain and build pipeline

- **[PLAT-BUILD-OUTPUT-MATCHES-DEV-RESOLUTION] Build output matches development module resolution** — The application build compiles with decorator metadata enabled, type-checking on and path aliases resolved from the shared configuration, so compiled output matches development module resolution.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/nest/nest-cli.config.json`, `configs/swc/swc.config.json` · Src: [1]
- **[PLAT-DEV-PROD-SHARED-ENTRYPOINT] Development and production share one entrypoint path** — Development and production start the same ESM entrypoint through the configured loaders, with no divergent transpilation step between them.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `configs/nest/nest-cli.config.json`, `package.json`, `Dockerfile` · Src: [1], [2]
- **[PLAT-BUILD-PIPELINE-VERIFIES-ESM-ENTRYPOINT] Build pipeline verifies the production entrypoint** — The build emits the documented ESM production entrypoint, and the CI build job fails when that entrypoint is missing.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `package.json`, `configs/typescript/tsconfig.app.json`, `.github/actions/build/action.yml` · Src: [2], project: docs/architecture.md

## 2. Server bootstrap and runtime configuration

- **[PLAT-CORS-POLICY-VALIDATED-CONFIG] CORS policy derives from validated configuration** — The CORS policy is constructed from validated configuration and applied once at bootstrap, never assembled per request from raw environment variables.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/infrastructure/api/config/validators/cors/cors.validator.ts` · Src: [3], [4]
- **[PLAT-STARTUP-LOGS-BUFFERED-LOGGER-READY] Startup logs are buffered until the logger is ready** — The bootstrap creates the application with log buffering enabled and installs the structured logger before the server listens, so no startup log line is lost.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/server/server.ts` · Src: [8]

## 3. Environment and configuration

- **[PLAT-CONFIG-SCHEMA-FAILS-BOOT] Invalid configuration exits non-zero at boot** — The configuration layer validates the parsed environment against the schema and exits non-zero at boot when a required variable is missing or invalid, naming the offending variable in the log.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/config/**` · Src: [3], [4]

## 4. Dockerfile and image

- **[PLAT-FINAL-IMAGE-PRUNED-PRODUCTION-DEPENDENCIES] The final image holds pruned production dependencies and compiled output** — The final runtime stage contains only pruned production dependencies and compiled application output, with no lockfile-driven install at runtime; the build stage prunes development dependencies after building and the runtime stage receives only the pruned production set.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [5], [6], [7]

## 5. Lifecycle and shutdown

- **[PLAT-SHUTDOWN-ACTIVE-REQUESTS-SETTLE] Shutdown settles active requests** — Once shutdown begins the server accepts no new connections, settles active in-flight requests before exit (completing them or following the documented termination contract) within the documented platform stop grace, completes the shutdown lifecycle and exits.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**` · Src: [8], [9], project: docs/operations.md

## 6. Container and compose configuration

- **[PLAT-ACCEPTANCE-DATABASE-PINNED-HEALTHCHECK-AWAITED] Acceptance database is pinned, health-checked and awaited** — The acceptance-test database service pins its image to an exact tag, declares a bounded health check independent of the test failpoints the acceptance suite manipulates, and is awaited by CI before the suite runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docker/goat-it-api-acceptance-tests/**` · Src: [10]

## Sources

[1] NestJS — SWC (blazing fast builds) — https://docs.nestjs.com/recipes/swc — fetched 2026-11-04 (Nest CLI 12.x installed)
[2] Node.js — Command-line API (`--import`) — https://nodejs.org/api/cli.html — fetched 2026-11-04 (Node 26.13.0 installed)
[3] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-11-04 (last updated 2017)
[4] NestJS — Configuration — https://docs.nestjs.com/techniques/configuration — fetched 2026-11-04 (@nestjs/config 12.0.x installed)
[5] Docker — Building best practices — https://docs.docker.com/build/building/best-practices/ — fetched 2026-11-04 (undated)
[6] nodejs/docker-node — Docker and Node.js Best Practices — https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md — fetched 2026-11-04 (main branch)
[7] Snyk — 10 best practices to containerize Node.js web applications with Docker — https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/ — fetched 2026-11-04 (2022-09-14)
[8] NestJS — Lifecycle events — https://docs.nestjs.com/fundamentals/lifecycle-events — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/core 12.3.2)
[9] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
[10] Docker Compose — Services top-level element (healthcheck) — https://docs.docker.com/reference/compose-file/services/ — fetched 2026-11-04 (Compose Specification)
