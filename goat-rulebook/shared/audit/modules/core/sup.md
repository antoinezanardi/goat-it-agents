# SUP — core module

## Secret-leak prevention

- **[SUP-ENVIRONMENT-FILE-GIT-IGNORE] Environment files are git-ignored** — Ignore rules cover every local and deployed environment file and re-include only the committed templates and test fixtures.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[SUP-TRACKED-ENVIRONMENT-FILE-ABSENCE] No local or deployed environment file is tracked** — The tracked file list contains no environment file other than the documented templates and test fixtures, in particular no force-added local, staging or production file.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[SUP-TRACKED-ENV-FILE-LIVE-CREDENTIAL-ABSENCE] Tracked environment files contain no live credentials** — Committed environment templates and test fixtures contain only placeholders or test and sandbox values, with no production or staging credential, secret, token, password, data source name, signing secret or private key.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [1], [2], project: @decision
- **[SUP-FULL-HISTORY-SECRET-SCAN] Full-history secret scan** — A secret scan of the whole git history (including deleted env files and keys) reports no live secret.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2]
- **[SUP-LEAKED-SECRETS-ROTATED] Leaked secrets rotated** — Every secret ever found in history has been rotated at its provider, not only deleted from the tree.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [2]

## Sources

[1] GitHub Docs: About secret scanning — https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning (fetched 2026-11-04)
[2] OpenSSF Best Practices: Passing criteria — https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
