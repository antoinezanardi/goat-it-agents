# PLAT — nuxt module

## Environment and configuration

- **[PLAT-RUNTIME-OVERRIDABLE-KEYS-DECLARED] Runtime-overridable keys are declared** — Every setting the deployment changes without a rebuild is a declared runtime configuration key overridden by its matching environment variable, and no runtime configuration default reads a differently named process environment variable, which only works at build time (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1]
- **[PLAT-STRING-SETTINGS-DESTR-CASTING] String settings survive environment casting** — Boot validation rejects non-string values for string settings, because the runtime casts environment values to their natural type, and the environment documentation tells operators to quote numeric- or JSON-looking strings (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[PLAT-BUILD-RUNTIME-VALUES-CONSISTENT] Build-time values stay consistent at runtime** — Variables consumed at build time come from per-environment build arguments, and a variable also read at runtime is re-declared in the production stage from the same build argument so client and server agree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision

## Sources

[1] Nuxt — Runtime Config — https://nuxt.com/docs/4.x/guide/going-further/runtime-config — fetched 2026-10-31 (library nuxt 4.6)
[2] The Twelve-Factor App — V. Build, release, run — https://12factor.net/build-release-run — fetched 2026-10-31 (last updated 2017)
