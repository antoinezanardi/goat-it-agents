# PLAT — container-image module

## Dockerfile and image

- **[PLAT-BASE-IMAGES-PINNED-VERSION-DIGEST] Base images pin an exact version and digest** — Every container stage base image uses an exact version tag paired with a cryptographic digest; floating (`latest` included), variant-only and untagged images are absent.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2]
- **[PLAT-PRODUCTION-STAGE-OUTPUT-ONLY] Final image ships only the documented runtime artifacts** — The final stage starts from a minimal runtime base separate from the build stage and holds only the runtime artifacts the documented image policy allows, with no source tree, no dependency installation, no development dependency, no compiler toolchain and no application-root dependency directory unless the documented image policy requires one.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [3], [4], project: @decision
- **[PLAT-RUNTIME-CONTAINER-NON-ROOT-USER] Runtime container runs as a non-root user** — The last user of the final stage is a dedicated non-root runtime user and every file copied into that stage is explicitly owned by that user.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [5], [6], [3], [2]
- **[PLAT-BUILD-CONTEXT-EXCLUDES-ARTIFACTS-CREDENTIALS] Build context excludes local artifacts and credentials** — The build-context ignore file excludes version-control metadata, local artifacts, dependencies, build output, coverage, tests, documentation, CI configuration, the container build file, environment files, credential files, package-registry credentials and key material, so no copy step can pull secrets or local artifacts into a layer.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [4]
- **[PLAT-DEPENDENCY-INSTALLATION-CACHED-INDEPENDENTLY] Dependency installation caches independently of source changes** — Dependency manifests and only the inputs required by dependency installation are copied before installation, and application sources are copied after it, so source-only changes do not invalidate the installation layer.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [4]
- **[PLAT-RUNTIME-STAGE-PRODUCTION-MODE] Runtime stage boots in production mode** — The final stage sets the production runtime mode and the production start command keeps the same mode, so the process never boots with development semantics.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], [4], [14], [18]
- **[PLAT-CONTAINER-STARTS-RUNTIME-EXEC-FORM] Container starts the runtime directly in exec form** — The final image starts the runtime process directly in exec form on the built entrypoint, with no shell-form or package-manager wrapper, so stop signals reach the application process.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [3], [2], [4]
- **[PLAT-RUNTIME-INIT-PROCESS-SIGTERM-SIGNAL] Runtime runs with an init process and explicit stop signal** — The runtime process does not run as an unguarded PID 1: the image uses an init entrypoint or the documented run configuration enables an init process, and the stop signal is `SIGTERM`, set explicitly or documented as the default.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [3], [7], [4], project: @decision
- **[PLAT-CONTAINERFILE-LINT-JUSTIFIED-SUPPRESSIONS] Containerfile lint passes with justified suppressions** — Containerfile linting passes with no findings, and every inline suppression carries a written justification.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [2]
- **[PLAT-CONTAINER-HEALTHCHECK-LIVENESS-NOT-READINESS] Container health check probes liveness, never readiness** — The final-stage health check performs a real GET on the documented liveness endpoint of the configured port, never the readiness endpoint, with a tool present in the runtime image; its timeout, interval, retry count and start period follow the documented health-check policy, the timeout being lower than the interval and the start period covering the measured cold-boot time.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [6], [8], [16], [17], project: @decision
- **[PLAT-PLATFORM-IMAGES-BOOT] Every published platform image boots** — For each platform of the published manifest list, running the image on that platform starts the application and its documented liveness signal succeeds, and any native binary in the image matches the target architecture and C library.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [3], [4], [9], project: @decision
- **[PLAT-COLD-BOOT-TIME-MEASURED] Cold-boot time is measured and budgeted** — Cold-boot time is measured per release and recorded against the documented budget, so the health-check start period stays justified.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [6], [8], project: @decision
- **[PLAT-NO-WRITES-OUTSIDE-TMPFS] No runtime writes outside tmpfs** — With a read-only root filesystem and a tmpfs temporary directory, the production image boots and serves the documented routes for the documented soak duration without a read-only filesystem error, any writable data file living on tmpfs or in memory.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5], [10], [20], project: @decision

## Build secrets and image scanning

- **[PLAT-BUILD-ARGS-ENV-NO-CREDENTIALS] Build arguments and environment declarations carry no credentials** — No build argument or environment instruction of any image stage carries a token, key or password, only non-secret build values; a build step that needs a credential reads it from a required build secret mount.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [11], [5], [2], [6]
- **[PLAT-NO-SECRET-IMAGE-HISTORY] No secret in image history** — The untruncated image history contains no token, registry authentication line, application secret value or key material.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [11], [4]
- **[PLAT-FINAL-IMAGE-NO-SECRET-FILES] Final image has no secret files** — A filesystem search of the final image for environment files, package-registry credential files, private keys, credential-bearing certificate files and every other documented secret filename pattern returns nothing; public CA and trust certificates are allowed.
  Evidence: `command` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [5], [4], project: @decision
- **[PLAT-BLOCKING-IMAGE-SCAN] Image vulnerability scan is blocking** — Every pushed image is scanned before deployment by a scanner that fails the build on high or critical vulnerabilities; unfixed findings are waived only through a scoped waiver, never filtered out by default, and the scanner is never left in a non-blocking mode.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [5], [12]
- **[PLAT-SCAN-WAIVERS-EXPIRE] Scan waivers are scoped and expire** — When an image scan exists, its step never continues on error, no blanket ignore file is used and each waiver names one finding with an expiry date and a statement.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [13]
- **[PLAT-BASE-IMAGE-NOT-EOL] Base image stays supported and refreshed** — The runtime major and base distribution release of the runtime base image are vendor-supported, and the pinned base is refreshed to a current supported release on the documented cadence; a rebuild that keeps the same pinned digest does not satisfy this requirement. Manual verification: the maintainer confirms the pinned runtime base tag and digest sit on a vendor-supported line and were refreshed within the documented refresh cadence, citing the digest-update commits or automation pull requests and the vendor support schedule recorded in the audit workspace.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [12], project: @decision

## Container and compose configuration

- **[PLAT-TEST-CONTAINERS-UNPRIVILEGED-NO-HOST-MOUNTS] Repository-defined containers run unprivileged without host mounts** — No container service defined in the repository runs privileged, uses host networking or bind-mounts host paths into the container.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5]
- **[PLAT-NO-CONTAINER-RUNTIME-SOCKET-MOUNT] No container runtime socket is mounted into a container** — No compose definition, deploy script or workflow mounts the container runtime socket into a container.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [5]

## Toolchain and build pipeline

- **[PLAT-BUILD-OUTPUT-NEVER-COMMITTED] Build output is never committed** — The build output directory is git-ignored and no workflow or hook reads a committed build artifact, so every environment builds from source.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14]

## Runtime deployment

- **[PLAT-RELEASE-VERSION-TAGS-IMMUTABLE] Release version tags are immutable** — Each production release publishes an immutable version tag beside any moving tag, no environment overwrites an existing version tag with a new image, and non-production images also receive a unique, never reused tag.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [14], [9]
- **[PLAT-DEPLOYED-HOSTS-PINNED-IDENTIFIABLE-IMAGE] Deployed hosts run an identifiable pinned image** — The update procedure of every environment in the documented deployment model pull and run a version tag or digest, never only a moving tag or branch tag, so the running image is identifiable and redeployable.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [14]
- **[PLAT-IMAGE-TAGS-MATCH-HOST-ARCHITECTURES] Pushed image tags match the deployment host architectures** — Every pushed image tag publishes a manifest covering every platform of the documented platform set, including the architecture of every deployment target of the documented deployment model.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [9], project: @decision
- **[PLAT-STAGING-PRODUCTION-SHARED-BUILD-DEFINITION] Staging and production images share one build definition** — Images of every documented environment build from the same container definition and target with identical build-argument names and platform matrix; only image tags and values differ.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [15], [9]
- **[PLAT-CONTAINER-SUPERVISION-DOCUMENTED] Production supervision is documented** — The restart policy, stop grace period, environment injection and published port of every documented deployed container are versioned in the repository or documented with the external file that holds them, as the documented deployment model requires, including the platform default stop grace period, how a deployment changes the stop grace period and which container health directives leave it unchanged, and no unused production definition claims to own the runtime.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [10], [17], project: @decision
- **[PLAT-STOP-GRACE-EXCEEDS-SHUTDOWN] Host stop grace exceeds the shutdown timeout** — The container runtime of every environment in the documented deployment model allow more time between `SIGTERM` and `SIGKILL` than the application's shutdown timeout, never only the container engine's default stop timeout.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [7], [19], project: @decision
- **[PLAT-LEAST-PRIVILEGE-RUNTIME] Production container runs with least privilege** — The production container of the documented deployment model runs with all capabilities dropped and no-new-privileges enabled, and never in privileged mode.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [5]
- **[PLAT-CONTAINER-RESOURCE-LIMITS] Production container has resource limits** — The production container of the documented deployment model has memory, CPU and process-count limits.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [5], [3]

## Sources

[1] Docker — Building best practices — https://docs.docker.com/build/building/best-practices/ — fetched 2026-11-04 (undated)
[2] Hadolint — Rules — https://github.com/hadolint/hadolint#rules — fetched 2026-11-04 (master, DL3000–DL4006)
[3] nodejs/docker-node — Docker and Node.js Best Practices — https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md — fetched 2026-11-04 (main branch)
[4] Snyk — 10 best practices to containerize Node.js web applications with Docker — https://snyk.io/blog/10-best-practices-to-containerize-nodejs-web-applications-with-docker/ — fetched 2026-11-04 (2022-09-14)
[5] OWASP — Docker Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html — fetched 2026-11-04 (rolling content)
[6] Docker — Dockerfile reference — https://docs.docker.com/reference/dockerfile/ — fetched 2026-11-04 (current)
[7] The Twelve-Factor App — IX. Disposability — https://12factor.net/disposability — fetched 2026-11-04 (last updated 2017)
[8] Kubernetes — Liveness, Readiness, and Startup Probes — https://kubernetes.io/docs/concepts/workloads/pods/probes/ — fetched 2026-11-04 (Kubernetes docs)
[9] Docker — Multi-platform builds — https://docs.docker.com/build/building/multi-platform/ — fetched 2026-11-04 (undated)
[10] The Twelve-Factor App — VI. Processes — https://12factor.net/processes — fetched 2026-11-04 (last updated 2017)
[11] Docker — Build secrets — https://docs.docker.com/build/building/secrets/ — fetched 2026-11-04 (undated)
[12] Trivy — trivy image CLI reference — https://trivy.dev/latest/docs/references/configuration/cli/trivy_image/ — fetched 2026-11-04 (v0.67.x docs)
[13] Trivy — Filtering — https://trivy.dev/latest/docs/configuration/filtering/ — fetched 2026-10-31 (v0.67 docs)
[14] The Twelve-Factor App — V. Build, release, run — https://12factor.net/build-release-run — fetched 2026-11-04 (last updated 2017)
[15] The Twelve-Factor App — X. Dev/prod parity — https://12factor.net/dev-prod-parity — fetched 2026-11-04 (last updated 2017)
[16] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
[17] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
[18] Nuxt — Deployment — https://nuxt.com/docs/4.x/getting-started/deployment — fetched 2026-10-31 (Nuxt 4.x docs)
[19] Nitro — Node.js runtime (node_server preset) — https://github.com/nitrojs/nitro/blob/v2.13.5/docs/2.deploy/10.runtimes/1.node.md — fetched 2026-10-31 (library nitropack 2.13)
[20] Nuxt Content — Configuration — https://content.nuxt.com/docs/getting-started/configuration — fetched 2026-10-31 (library @nuxt/content 3.16)
