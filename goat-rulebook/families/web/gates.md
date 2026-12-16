## Web application gate defaults (web family)

These are generic web-family gate defaults. Profile `scripts`/`qualityGate` and the repository's own gate docs are authoritative for exact commands and limits.

- **Lint:** run the configured oxlint fix variant first, then the ESLint fix variant; scoped file arguments are allowed during fix loops; follow the profile scripts for exact flags.
- **Typecheck:** use the framework typecheck command (`nuxt typecheck`); no auto-fix. Fix type errors at the root and re-run.
- **Unit tests:** Vitest with coverage; the coverage threshold is 100% unless the consumer overlay overrides it. Scoped spec files may be used during fix loops; the full coverage run validates the step at the end.
- **Acceptance tests:** Cucumber + Playwright against the freshly built web app. Fix-loop scoping uses `--tags "<tag>"` only; never invoke Cucumber by feature/file path and never run untagged during fix loops. The final acceptance step runs the full untagged suite. Build first when artifacts may be stale; never patch around a stale build.
- **Mock and setup registration:** new mock files or setup changes must update the matching Vitest setup registrations required by the repository; a failing test caused by an unregistered mock is fixed in the registration, not by weakening the test.
- **Test fixes:** when the failing gate is a test, follow `audit/unit-tests.md` / `audit/acceptance-tests.md`; never add `xit`/`skip`, remove assertions, lower coverage thresholds or weaken setup to make a gate pass.
