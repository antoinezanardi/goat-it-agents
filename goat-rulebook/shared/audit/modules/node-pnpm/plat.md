# PLAT — node-pnpm module

## Toolchain and build pipeline

- **[PLAT-RUNTIME-VERSION-SINGLE-EFFECTIVE-VALUE] Runtime version has one effective value** — The runtime version declared in the version file, the package engine constraint, every container base image tag and the CI setup resolve to the same exact version, CI installing it from the single version source (verified: pnpm 12.25.1).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [2], [5], [3]
- **[PLAT-PACKAGE-MANAGER-VERSION-ALIGNMENT] Package manager version matches across image, CI and manifest** — The package manager version installed in the container image and in CI equals the version declared in the package manifest, CI installing it from that single version source (verified: pnpm 12.25.1).
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3]

## Lifecycle and shutdown

- **[PLAT-HEAP-SIZED-TO-MEMORY-LIMIT] Heap is sized to the container memory limit** — When the runtime has a memory limit, the Node maximum old-space size is set to the documented share of it, or the cgroup-aware default is verified under load without out-of-memory kills.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [4], [2], project: @decision

## Sources

[1] Docker — Building best practices — https://docs.docker.com/build/building/best-practices/ — fetched 2026-11-04 (undated)
[2] nodejs/docker-node — Docker and Node.js Best Practices — https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md — fetched 2026-11-04 (main branch)
[3] pnpm — Installation — https://pnpm.io/installation — fetched 2026-11-04 (pnpm 12.16.1 installed)
[4] OWASP — Docker Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html — fetched 2026-10-31 (rolling content)
[5] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-11-04 (live criteria)
