# ARCH — core module

## File placement and naming

- **[ARCH-PLACEMENT-FOLLOWS-DECISION-TREE] Placement follows the decision tree** — Every added or moved file sits where the documented placement decision tree puts it, with no undocumented top-level folder and no catch-all bucket directory.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: project: @decision
- **[ARCH-FILENAME-ENCODES-ARTIFACT-KIND] Filename encodes the artifact kind** — Every file name follows the documented naming form for its artifact kind, and every directory name follows the documented naming convention.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision

## Decision records

- **[ARCH-DEVIATIONS-RECORDED-AS-DECISIONS] Deviations and new boundaries are decided, not invented** — Every placement that departs from the architecture guide matches a named exception or recorded decision, every new root folder, layer category, import alias or test project arrives with an approved design and the matching guide update in the same change, and any decision log uses a standard record template with status and date.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [3], project: @decision

## Sources

[1] Refactoring Guru — Code smells: https://refactoring.guru/refactoring/smells (fetched 2026-11-04)
[2] ADR GitHub organization — homepage — https://adr.github.io/ — fetched 2026-10-31 (current)
[3] ADR GitHub organization — ADR Templates — https://adr.github.io/adr-templates/ — fetched 2026-10-31 (updated 2026-07-07)
