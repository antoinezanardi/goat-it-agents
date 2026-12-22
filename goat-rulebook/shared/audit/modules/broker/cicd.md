# CICD — broker module

## Deployment through the central broker

- **[CICD-DEPLOY-BROKER-ONLY-NO-HOST-CREDENTIALS] Deploy path is broker-only without application host credentials** — No application workflow opens an SSH session or holds any deployment-host credential, host-key trust entry or server target; every deploy job delegates the deployment to the documented central broker, which alone holds host credentials.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [1], [2], project: @decision
- **[CICD-DEPLOY-APP-KEY-MATERIAL-CONTAINED] Deploy application key material is confined to token minting** — The deployment application private key is never written to a file, echoed or exported to shell steps, and every installation token minted from it is bound only to the steps that consume it and revoked at job end.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2], project: @decision
- **[CICD-BROKER-DISPATCH-INPUTS-PASSED-SAFELY] Deployment dispatch inputs are passed safely** — Every deployment dispatch passes its documented inputs through environment variables and quoted arguments, with no workflow expression interpolated into a shell body, and fails before dispatch when a required input or token is missing.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [3], project: @decision
- **[CICD-DEPLOY-CREDENTIALS-SHORT-LIVED] Deployment credentials are short-lived** — Deployment dispatch and visibility use short-lived installation tokens minted per job and revoked at job end instead of long-lived stored host credentials.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1], [2]
- **[CICD-DEPLOY-IDENTITY-RESTRICTED] Host deploy identity is restricted** — The central broker's host deploy identity can execute only the audited deployment dispatcher and holds no interactive shell, repository credential or registry credential.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [2], project: @decision

## Deploy safety and credentials

- **[CICD-DEPLOY-JOBS-USE-ENVIRONMENTS] Deploy jobs use deployment environment gates** — Every deploy job dispatches to exactly one documented broker environment for its trigger, and any post-deploy probe it runs targets the public URL documented for that environment.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [2], [4], project: @decision
- **[CICD-ENVIRONMENT-PROTECTION-RULES] Deployment environments enforce the documented branch and tag policy** — Every deployment environment used by the image build and deploy path enforces the documented deployment branch and tag policy, restricting deployments to the documented refs and name patterns.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [4], project: @decision
- **[CICD-ENVIRONMENT-APPROVAL-RULE] Production deployment environments require approval or a documented exception** — Every production deployment environment requires a required-reviewer or wait-timer rule, or the decision doc records the documented exception.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [4], project: @decision
- **[CICD-ENVIRONMENT-ADMIN-BYPASS-DISABLED] Deployment environments disallow administrator bypass** — Administrator bypass is disabled on every deployment environment used by the image build and deploy path.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [4], project: @decision

## Sources

[1] OWASP Top 10 CI/CD Security Risks (CICD-SEC-1…10) — https://owasp.org/www-project-top-10-ci-cd-security-risks/ — fetched 2026-11-04 (live page)
[2] GitHub Docs: Security hardening for GitHub Actions — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions — fetched 2026-11-04 (live docs)
[3] zizmor: Audit Rules — https://docs.zizmor.sh/audits/ — fetched 2026-10-31 (docs including v1.31 changes)
[4] GitHub Docs: Deployments and environments — https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments — fetched 2026-12-22 (live docs; verified protection rules, wait timer, deployment branch/tag policies and administrator bypass)
