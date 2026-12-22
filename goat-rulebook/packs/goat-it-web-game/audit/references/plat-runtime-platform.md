# PLAT — Runtime platform (containers, config, deployment)

Runtime platform of the Goat It Web Game: the multi-stage container image that turns the Nuxt 4 SSR app into a Nitro `node-server` image, build-time secret handling and image vulnerability scanning, twelve-factor runtime configuration (`runtimeConfig`, `NUXT_*` variables, boot validation, toolchain versions), process lifecycle and graceful shutdown, the liveness and readiness probe design and the container health check, how images are tagged and run on the VPS (multi-arch images, broker deployment via `antoinezanardi/goat-it-infra`, single container), and the contract the external reverse proxy must honour.

The professional bar is a minimal, non-root, reproducible image that holds no secret, boots only from valid configuration, drains requests on stop, exposes dependency-free liveness and bounded readiness probes, and runs pinned and least-privileged behind a documented proxy.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** workflow hardening, required checks, deploy credentials, digest promotion → CICD · uptime monitors, runbooks, rollback procedure, post-deploy verification → OPS · SBOM, provenance attestations, dependency audits, Renovate → SUP · app-level security headers (HSTS, CSP), rate-limit keying, secrets in the built bundle → SEC · upstream timeouts and retries inside the app → REL. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Environment and configuration](#1-environment-and-configuration)
- [Sources](#sources)

## 1. Environment and configuration

- **[PLAT-NODE-SUPPORTS-NATIVE-SQLITE] Node supports the native SQLite connector** — When the content module selects the native SQLite connector, the runtime image's Node version provides the built-in SQLite module that connector requires (verified: @nuxt/content 3.16).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `nuxt.config.ts`, `Dockerfile` · Src: [1]

## Sources

[1] Nuxt Content — Configuration — https://content.nuxt.com/docs/getting-started/configuration — fetched 2026-10-31 (library @nuxt/content 3.16)
