# STACK — node-pnpm module

## Node and pnpm runtime alignment

- **[STACK-RUNTIME-MAJOR-DEPENDENCY-ENGINE-MINIMUM] The declared runtime major satisfies every dependency minimum** — The declared runtime engine major is at least every production dependency's engine minimum, and no runtime API used by the application is newer than the declared engine.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [3], project: @decision

## Sources

[1] Fastify — V5 migration guide: https://fastify.dev/docs/latest/Guides/Migration-Guide-V5/ (fetched 2026-11-04)
[2] Mongoose — Migrating from 8.x to 9.x: https://mongoosejs.com/docs/migrating_to_9.html (fetched 2026-11-04)
[3] nestjs-pino — README: https://github.com/iamolegga/nestjs-pino (fetched 2026-11-04)
