# SUP — container-image module

## Provenance, SBOM and attestations

- **[SUP-BUILD-PROVENANCE-ATTESTATION] Build provenance attestation** — The image publishing job attests the pushed image digest and publishes the attestation to the registry.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1]
- **[SUP-PROVENANCE-VERIFIABLE] Provenance verifiable** — When the image is attested, its provenance attestation verifies successfully for the latest published production and staging images.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [1]
- **[SUP-SBOM-ATTESTATION-ATTACHED] SBOM attestation attached** — The image build attaches an SPDX SBOM attestation to the pushed digest.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2]
- **[SUP-BUILD-STAGE-SBOM-COVERAGE] Build-stage SBOM coverage** — When an SBOM attestation is generated, builder-stage dependencies are scanned, not only the final runtime stage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2]
- **[SUP-SBOM-PUBLISHED-AND-NON-EMPTY] SBOM published and non-empty** — The SBOM of the latest published image is retrievable from the registry attestation or a release asset and lists the application packages shipped in the image.
  Evidence: `command` · Diff: ✗ · Severity: medium · Src: [2], [3]

## Sources

[1] GitHub Docs: Using artifact attestations to establish provenance for builds — https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds — fetched 2026-10-31 (accessed 2026-10-31)
[2] Docker Docs: SBOM attestations — https://docs.docker.com/build/metadata/attestations/sbom/ — fetched 2026-10-31 (accessed 2026-10-31)
[3] OpenSSF Scorecard check documentation — https://github.com/ossf/scorecard/blob/main/docs/checks.md — fetched 2026-10-31 (main branch)
