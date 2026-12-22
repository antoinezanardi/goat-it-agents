# DOCS — node-pnpm module

## Documentation drift

- **[DOCS-LICENSE-DECLARED-CONSISTENTLY] Project license is declared consistently** — The license file, the manifest license field, the README license section and any license badge name the same license and copyright holder.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], [9]

## README and onboarding

- **[DOCS-ONBOARDING-PREREQUISITES-TOOLCHAIN] Onboarding prerequisites match the enforced toolchain** — The installation section of the README names the runtime version source, the package manager declared in the manifest and the container runtime needed by local services, and recommends no alternative package manager for commands whose lockfile belongs to the declared one.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [1]
- **[DOCS-ONBOARDING-COMMANDS-RESOLVE] Documented commands exist and resolve** — Every package-manager command quoted in the README, the contributing guide and the maintained guides is valid for the documented package manager: script invocations resolve to a declared project script, built-in commands are accepted as built-ins, the documented package manager and named flags are used, and no dead, renamed or alternative-manager command is advertised.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [3], [1], [4], [5], [6], [7], [8], project: @decision
- **[DOCS-ONBOARDING-DEVELOPER-ENTRY-POINTS] The README covers the developer entry points** — The README provides or links explicit sections for installation, development run, build, tests and code analysis.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [1]

## Developer experience

- **[DOCS-REPOSITORY-SCRIPTS-DOCUMENTED-DISCOVERABLE] Every repository script is documented and discoverable** — Every package script has a one-line purpose somewhere a contributor can find it or is explicitly marked internal, and script names follow one documented naming scheme with one verb per action.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [8]
- **[DOCS-EXECUTABLE-INVOCATIONS-RUN] Documented executable invocations run** — Every one-off package executor invocation quoted in the README, the contributing guide and the maintained guides runs with the installed tool versions and accepts every flag it names, with no removed flag, renamed binary or missing peer.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1], [8]

## Sources

[1] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 — fetched 2026-10-31 (version-less live criteria)
[2] GitHub Docs: Creating a default community health file — https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file — fetched 2026-10-31 (undated live docs)
[3] GitHub Docs — About the repository README file: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes (fetched 2026-11-04)
[4] pnpm — run command: https://pnpm.io/cli/run (fetched 2026-12-16)
[5] pnpm — pm command: https://pnpm.io/cli/pm (fetched 2026-12-16)
[6] pnpm — install command: https://pnpm.io/cli/install (fetched 2026-12-16)
[7] pnpm — test command: https://pnpm.io/cli/test (fetched 2026-12-16)
[8] Diátaxis: Towards a theory of quality in documentation — https://diataxis.fr/quality/ — fetched 2026-10-31 (undated)
[9] pnpm licenses — https://pnpm.io/cli/licenses — fetched 2026-10-31 (pnpm 12 docs; installed pnpm 12.16)
