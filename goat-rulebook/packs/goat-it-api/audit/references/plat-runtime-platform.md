# PLAT — Runtime platform (containers, config, deployment)

Scope: the runtime platform of the API — container image construction and hygiene, build-secret handling and image scanning, container and compose configuration, environment-driven configuration and boot validation, toolchain alignment, build pipeline integrity, server bootstrap and lifecycle, and deployment runtime behavior.

The professional bar: the shipped image contains only compiled output and production dependencies, configuration is validated fail-fast at boot, no credential or local artifact reaches an image layer, and the deployed process identifies, stops and recovers deterministically.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** workflow definitions, required checks, deploy credentials, digest promotion → CICD · health checks at runtime, uptime monitors, runbooks, rollback procedure, post-deploy verification → OPS · shutdown/timeout semantics inside the app → REL · headers/rate limiting → SEC

## Contents

- [1. Dockerfile and image](#1-dockerfile-and-image)
- [2. Build secrets and image scanning](#2-build-secrets-and-image-scanning)
- [3. Container and compose configuration](#3-container-and-compose-configuration)
- [4. Environment and configuration](#4-environment-and-configuration)
- [5. Node and engine](#5-node-and-engine)
- [6. Build pipeline](#6-build-pipeline)
- [7. Server bootstrap and runtime configuration](#7-server-bootstrap-and-runtime-configuration)
- [8. Deployment runtime](#8-deployment-runtime)
- [Sources](#sources)

## 1. Dockerfile and image

- **[PLAT-BASE-IMAGES-PINNED-VERSION-DIGEST] Base images pin an exact version and digest** — Every container stage base image uses an exact version tag paired with a cryptographic digest; floating, variant-only and untagged images are absent.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [1], [6]
- **[PLAT-PRODUCTION-STAGE-COMPILED-OUTPUT-PROD-DEPS] Production stage ships only compiled output and production dependencies** — The final runtime stage starts from a runtime base image separate from the build stage and contains only pruned production dependencies and compiled application output: no source tree, no lockfile-driven install at runtime and no compilers.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [1], [5], [7]
- **[PLAT-RUNTIME-CONTAINER-NON-ROOT-USER] Runtime container runs as a non-root user** — The final stage runs as a non-root runtime user and every copied file in that stage is owned by that user rather than root.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile` · Src: [3], [4], [5], [6]
- **[PLAT-BUILD-CONTEXT-EXCLUDES-ARTIFACTS-CREDENTIALS] Build context excludes local artifacts and credentials** — The container build context excludes version-control metadata, local artifacts, dependencies, build output, tests, documentation, CI configuration, environment files and credential files, so no build copy can pull secrets or local artifacts into a layer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.dockerignore` · Src: [1], [7]
- **[PLAT-DEPENDENCY-INSTALLATION-CACHED-INDEPENDENTLY] Dependency installation caches independently of source changes** — Dependency manifests and only the inputs required by dependency installation are copied before installation; application sources are copied after it, so source-only changes do not invalidate the dependency-installation layer.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile` · Src: [1], [7]
- **[PLAT-FINAL-IMAGE-NO-DEV-DEPENDENCIES] Final image contains no development dependencies** — The build stage prunes development dependencies after building and the runtime stage receives only the pruned production dependency set, so no development dependency ships in the final image.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile` · Src: [1], [7]
- **[PLAT-RUNTIME-STAGE-PRODUCTION-MODE] Runtime stage boots in production mode** — The runtime stage sets the production runtime mode and the production start command preserves it, so the process never boots with development semantics.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile` · Src: [5], [7]
- **[PLAT-CONTAINER-STARTS-RUNTIME-EXEC-FORM] Container starts the runtime directly in exec form** — The final image starts the runtime process directly in exec form on the compiled entrypoint, with no shell-form or package-manager wrapper, so stop signals reach the application process.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile` · Src: [1], [5], [6], [7]
- **[PLAT-CONTAINER-HEALTHCHECK-LIVENESS-NOT-READINESS] Container health check probes liveness, never readiness** — The container health check performs a real GET on the documented liveness root, never the readiness endpoint, using the documented probe timeout, interval, retry count and cold-boot start period.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `Dockerfile`, `docs/operations.md` · Src: [4], [8], project: docs/operations.md
- **[PLAT-RUNTIME-INIT-PROCESS-SIGTERM-SIGNAL] Runtime runs with an init process and explicit stop signal** — The runtime process is guarded as PID 1 by an init process through the image entrypoint or the documented run configuration, and the documented stop signal is `SIGTERM`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `Dockerfile`, `docs/operations.md` · Src: [4], [5], [9], project: docs/operations.md

## 2. Build secrets and image scanning

- **[PLAT-BUILD-ARGS-ENV-NO-CREDENTIALS] Build arguments and environment declarations carry no credentials** — No build argument or environment declaration in any image stage carries a token, key or password; build steps that need a credential mount it as a build secret.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `Dockerfile`, `.github/workflows/deploy-*.yml` · Src: [2], [3], [6]
- **[PLAT-FINAL-IMAGE-NO-SECRET-FILES] Final image has no files matching secret-scan patterns** — The documented secret-file scan of the final image reports no matches for its documented filename patterns; the pattern list defines the scanned surface.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [3], [7], project: docs/operations.md
- **[PLAT-CONTAINERFILE-LINT-JUSTIFIED-SUPPRESSIONS] Containerfile lint passes with justified suppressions** — Containerfile linting passes with no findings, and every inline suppression carries a written justification.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [6]

## 3. Container and compose configuration

- **[PLAT-ACCEPTANCE-DATABASE-PINNED-HEALTHCHECK-AWAITED] Acceptance database is pinned, health-checked and awaited** — The acceptance-test database service pins its image to an exact tag, declares a bounded health check independent of the test failpoints the acceptance suite manipulates, and is awaited by CI before the suite runs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docker/goat-it-api-acceptance-tests/**` · Src: [17]
- **[PLAT-PRODUCTION-SUPERVISION-DOCUMENTED-EXTERNAL] Production supervision is documented outside the repository** — The repository ships no production compose definition that claims to own the production runtime; restart policy, stop grace period and environment injection are documented in a maintained document that names the external runtime file holding them.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docker/**`, `docs/operations.md` · Src: [9], [11], project: docs/operations.md
- **[PLAT-TEST-CONTAINERS-UNPRIVILEGED-NO-HOST-MOUNTS] Test containers run unprivileged without host mounts** — No container service in the repository runs privileged, uses host networking or bind-mounts host paths into the container.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docker/**` · Src: [3]
- **[PLAT-NO-CONTAINER-RUNTIME-SOCKET-MOUNT] No container runtime socket is mounted into a container** — No compose definition, deploy script or workflow mounts the container runtime socket into a container.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `docker/**`, `.github/**` · Src: [3]

## 4. Environment and configuration

- **[PLAT-BOOT-ENV-SCHEMA-COVERS-VARIABLES] Boot environment schema covers every consumed variable** — The boot-time environment schema declares every variable the application reads with a type, validation and either a documented default or a documented no-default rule that fails at boot.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/config/schemas/env.schema.ts`, `src/infrastructure/api/config/**` · Src: [19], project: docs/architecture.md
- **[PLAT-INVALID-CONFIG-FAILS-FAST-BOOT] Invalid configuration fails fast at boot** — The configuration layer validates the parsed environment against the schema and exits non-zero at boot when a required variable is missing or invalid, naming the offending variable in the log.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/config/**` · Src: [10], [19]
- **[PLAT-ENV-TEMPLATE-MATCHES-SCHEMA-KEYS] Environment template matches the schema keys** — The environment example lists every schema key with a placeholder and its meaning, and lists no stale variable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `env/.env.example`, `env/.env.test`, `src/infrastructure/api/config/schemas/env.schema.ts` · Src: [10]
- **[PLAT-ENV-FILE-SELECTION-RUNTIME-MODE] Environment file selection follows the runtime mode** — The environment file path derives from the runtime mode, each mode loads only its documented environment file and production loads none, preventing an operator error from loading a test or local file in production.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/helpers/env/env.helpers.ts` · Src: [10], [19], project: docs/operations.md
- **[PLAT-CONFIG-DEFAULTS-NO-CREDENTIALS-PROXY-TRUST] Configuration defaults expose no credentials and disable proxy trust** — The schema defaults contain no credential, disable proxy trust and enforce minimum lengths on API keys; no configuration disables TLS certificate verification.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/config/schemas/env.schema.ts`, `env/.env.example` · Src: [10]
- **[PLAT-TEST-ENV-NO-PRODUCTION-VALUES] Test environment contains no production values** — The test environment file uses a dedicated database name and placeholder test credentials only and contains no production value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `env/.env.test` · Src: [10], [13]

## 5. Node and engine

- **[PLAT-RUNTIME-VERSION-SINGLE-EFFECTIVE-VALUE] Runtime version has one effective value across the repository** — The runtime version declared in the version file, the package engine range, every container base image tag and the CI setup resolve to the same exact version.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/node/.node-version`, `package.json`, `Dockerfile`, `.github/actions/install-project/action.yml` · Src: [1], [5], [21]
- **[PLAT-PACKAGE-MANAGER-VERSION-ALIGNMENT] Package manager version matches across image, CI and manifest** — The package manager version installed in the container image and in CI equals the version declared in the package manifest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `Dockerfile`, `.github/actions/install-project/action.yml` · Src: [21]
- **[PLAT-RUNTIME-BASE-IMAGE-SUPPORTED-MONTHLY] Runtime base image stays supported and refreshed monthly** — The runtime base image remains within vendor support: the runtime major and its base distribution release are supported, and the pinned base tag and digest are refreshed to a current supported base release on the documented refresh cadence; a rebuild that keeps the same pinned digest does not satisfy this requirement. Manual verification: the maintainer confirms the pinned runtime base tag/digest sits on a vendor-supported line and was refreshed to a current supported base within the documented refresh cadence, citing the digest-update commits/automation PRs and the vendor support schedule recorded in the audit workspace.
  Evidence: `manual` · Diff: ✗ · Severity: high · Look: `Dockerfile` · Src: [1], [15], project: docs/operations.md

## 6. Build pipeline

- **[PLAT-BUILD-OUTPUT-MATCHES-DEV-RESOLUTION] Build output matches development module resolution** — The application build compiles with decorator metadata enabled, type-checking on and path aliases resolved from the shared configuration, so compiled output matches development module resolution.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/nest/nest-cli.config.json`, `configs/swc/swc.config.json` · Src: [20]
- **[PLAT-BUILD-PIPELINE-VERIFIES-ESM-ENTRYPOINT] Build pipeline produces and verifies the ESM entrypoint** — The build emits the ESM entrypoint, and the CI build job fails when that entrypoint is missing.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `package.json`, `configs/typescript/tsconfig.app.json`, `.github/actions/build/action.yml` · Src: [22]
- **[PLAT-BUILT-OUTPUT-SECRET-SCANNED-BUILD-PATHS] Built output is secret-scanned on every build path** — The built-output secret scan runs after the CI build and inside the container build stage before pruning, fails closed when the scan itself errors, and never prints a detected secret value.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `scripts/checks/secrets/check-secrets-in-built-output.sh`, `.github/actions/build/action.yml`, `Dockerfile` · Src: [2], project: docs/ci-cd.md
- **[PLAT-BUILD-OUTPUT-NEVER-COMMITTED] Build output is never committed** — The build output directory is git-ignored and no workflow or hook reads a committed build artifact, so every environment builds from source.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.gitignore`, `.github/workflows/*.yml` · Src: [12]
- **[PLAT-DEV-PROD-SHARED-ENTRYPOINT] Development and production share one entrypoint path** — Development and production start the same ESM entrypoint through the configured loaders, with no divergent transpilation step between them.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `configs/nest/nest-cli.config.json`, `package.json`, `Dockerfile` · Src: [20], [22]

## 7. Server bootstrap and runtime configuration

- **[PLAT-STARTUP-LOGS-BUFFERED-LOGGER-READY] Startup logs are buffered until the logger is ready** — The bootstrap creates the application with log buffering enabled and installs the structured logger before the server listens, so no startup log line is lost.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/infrastructure/api/server/server.ts` · Src: [18]
- **[PLAT-CORS-POLICY-VALIDATED-CONFIG] CORS policy derives from validated configuration** — The CORS policy is constructed from validated configuration and applied once at bootstrap, never assembled per request from raw environment variables.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/infrastructure/api/config/validators/cors/cors.validator.ts` · Src: [10], [19]
- **[PLAT-GRACEFUL-SHUTDOWN-ENABLED-DOCUMENTED] Graceful shutdown is enabled and documented** — The bootstrap enables shutdown hooks, the database connection closes through the application lifecycle on `SIGTERM` and `SIGINT`, and the stop grace period contract is documented.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/server/server.ts`, `docs/operations.md` · Src: [9], [18], project: docs/operations.md
- **[PLAT-SERVER-BINDS-VALIDATED-HOST-PORT] Server binds only the validated host and port** — The server binds the host and port from validated configuration; the container environment and container health check use the same port.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/server.ts`, `src/infrastructure/api/config/**`, `Dockerfile` · Src: [14], [19]
- **[PLAT-PROD-START-IMAGE-RUNTIME-MODE-AGREEMENT] Production start and image agree on the runtime mode** — The production start script sets the production runtime mode before starting the runtime process, and the image declares the same mode.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `Dockerfile` · Src: [12]

## 8. Deployment runtime

- **[PLAT-RELEASE-VERSION-TAGS-IMMUTABLE] Release version tags are immutable** — Each production release publishes an immutable version tag beside the moving default tag, and no environment overwrites an existing version tag with a new image.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `.github/workflows/docker-build-and-push.yml` · Src: [12], [16]
- **[PLAT-IMAGE-TAGS-MATCH-HOST-ARCHITECTURES] Pushed image tags match the deployment host architectures** — Every pushed image tag publishes multi-architecture manifests covering each supported deployment host architecture.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [16]
- **[PLAT-STAGING-PRODUCTION-SHARED-BUILD-DEFINITION] Staging and production images share one build definition** — Staging and production images build from the same container definition with identical build-argument names and platform matrix; only image tags and environment values differ.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml` · Src: [13], [16]
- **[PLAT-DEPLOYED-HOSTS-PINNED-IDENTIFIABLE-IMAGE] Deployed hosts run an identifiable pinned image** — The staging and production update scripts pull and run a version tag or digest, never only a moving tag or branch tag, so the running image is identifiable and redeployable.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [12]

## Sources

[1] Docker — Building best practices — https://docs.docker.com/build/building/best-practices/ — fetched 2026-11-04 (undated)
[2] Docker — Build secrets — https://docs.docker.com/build/building/secrets/ — fetched 2026-11-04 (undated)
[3] OWASP — Docker Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html — fetched 2026-11-04 (rolling content)
[4] Docker — Dockerfile reference — https://docs.docker.com/reference/dockerfile/ — fetched 2026-11-04 (current)
[5] nodejs/docker-node — Docker and Node.js Best Practices — https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md — fetched 2026-11-04 (main branch)
[6] Hadolint — Rules — https://github.com/hadolint/hadolint#rules — fetched 2026-11-04 (master, DL3000–DL4006)
[7] Snyk — 10 best practices to containerize Node.js web applications with Docker — https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/ — fetched 2026-11-04 (2022-09-14)
[8] Kubernetes — Liveness, Readiness, and Startup Probes — https://kubernetes.io/docs/concepts/workloads/pods/probes/ — fetched 2026-11-04 (Kubernetes docs)
[9] The Twelve-Factor App — IX. Disposability — https://12factor.net/disposability — fetched 2026-11-04 (last updated 2017)
[10] The Twelve-Factor App — III. Config — https://12factor.net/config — fetched 2026-11-04 (last updated 2017)
[11] The Twelve-Factor App — VI. Processes — https://12factor.net/processes — fetched 2026-11-04 (last updated 2017)
[12] The Twelve-Factor App — V. Build, release, run — https://12factor.net/build-release-run — fetched 2026-11-04 (last updated 2017)
[13] The Twelve-Factor App — X. Dev/prod parity — https://12factor.net/dev-prod-parity — fetched 2026-11-04 (last updated 2017)
[14] The Twelve-Factor App — VII. Port binding — https://12factor.net/port-binding — fetched 2026-11-04 (last updated 2017)
[15] Trivy — trivy image CLI reference — https://trivy.dev/latest/docs/references/configuration/cli/trivy_image/ — fetched 2026-11-04 (v0.67.x docs)
[16] Docker — Multi-platform builds — https://docs.docker.com/build/building/multi-platform/ — fetched 2026-11-04 (undated)
[17] Docker Compose — Services top-level element (healthcheck) — https://docs.docker.com/reference/compose-file/services/ — fetched 2026-11-04 (Compose Specification)
[18] NestJS — Lifecycle events — https://docs.nestjs.com/fundamentals/lifecycle-events — fetched 2026-11-04 (NestJS 12.3.x installed)
[19] NestJS — Configuration — https://docs.nestjs.com/techniques/configuration — fetched 2026-11-04 (@nestjs/config 12.0.x installed)
[20] NestJS — SWC (blazing fast builds) — https://docs.nestjs.com/recipes/swc — fetched 2026-11-04 (Nest CLI 12.x installed)
[21] pnpm — Installation — https://pnpm.io/installation — fetched 2026-11-04 (pnpm 12.16.1 installed)
[22] Node.js — Command-line API (`--import`) — https://nodejs.org/api/cli.html — fetched 2026-11-04 (Node 26.13.0 installed)
