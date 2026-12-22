# DOCS — docs module

## Documentation set and registration

- **[DOCS-MAINTAINED-DOCUMENTS-REGISTERED] Every maintained document is registered** — Every maintained guide is registered in the repository documentation index with a one-line purpose, no listed entry is missing from disk, and git-ignored workflow artifacts stay unregistered.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[DOCS-PATHS-AND-ANCHORS-RESOLVE] Paths and anchors resolve** — Every backticked repository path and relative Markdown link in the README, the contributing guide and the maintained guides points to an existing file or directory, and every fragment matches an existing heading.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [2]
- **[DOCS-ARCHITECTURE-PLACEMENT-AUTHORITY] Architecture guide is the sole placement authority** — The architecture guide is the single source of truth for placement, naming, dependency direction and companion conventions; other documents link to it instead of restating different rules, and it links back to guides that own their procedures.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[DOCS-SPECIALIST-DOCS-LINKED-NOT-DUPLICATED] Specialist docs are linked, not duplicated** — When the README or the contributing guide touches a topic owned by a specialist document, it links that document instead of restating its rules, any unavoidable restatement is identical to the source, and the architecture guide describes top-level directories that match the tree.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[DOCS-NAMES-HEADING-STRUCTURE-CONSISTENT] Document names and heading structure are consistent** — Maintained documents use lowercase kebab-case markdown names except conventional community files, start with a single H1 title and use heading levels without gaps; a renamed document keeps one canonical path with no duplicate stub.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [2]
- **[DOCS-GUIDE-STANDARD-STRUCTURE] Guides follow the documented standard structure** — Every maintained guide follows the documented standard guide structure, which includes one H1 title, a scope paragraph, a table of contents, an audience section naming its readers and a neighbouring-guide block linking each related guide with a one-line purpose or an explicit none marker; it describes the repository as it is today and cites no closed issue or merged pull request.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[DOCS-WORKFLOW-ARTIFACTS-UNTRACKED-EXCLUDED] Workflow artifacts stay untracked and out of maintained docs** — Git-ignored workflow artifact directories remain untracked and outside the maintained documentation set, and no maintained guide depends on a file absent from a fresh clone.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], project: @decision
- **[DOCS-AIM-DOCS-ORGANIZED-BY-READER-NEED] Docs organized by reader need** — Each maintained document serves one documentation mode (tutorial, how-to guide, reference or explanation) and none mixes modes within a single section.
  Evidence: `manual` · Diff: ✗ · Severity: low · Src: [2]

## README and onboarding

- **[DOCS-ONBOARDING-PURPOSE-SETUP-ENTRYPOINTS] Onboarding states purpose, setup and entry points** — The first screen of the README names the product and gives a one-sentence, jargon-free purpose describing what it does, and the README provides or links explicit sections for documentation and licence.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4]
- **[DOCS-ONBOARDING-LINKS-INDEX-RESOLVE] Onboarding links and documentation index resolve** — Every badge and relative link in the onboarding document resolves, its documentation section lists exactly the maintained guides with current paths, and release, issue and contribution links target the live repository rather than a placeholder.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4]
- **[DOCS-BADGES-AND-LINKS-LIVE] Badges and external links are live** — Every badge and external link in the README resolves with HTTP 200 and no invalid image, any advertised live URL serves the current production release, workflow badges target existing workflows, the release badge shows the latest tag, the licence badge matches the licence file and no badge is repeated without reason.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [3]

## Documentation drift

- **[DOCS-DOCUMENTATION-BEHAVIOUR-SYNC] Documentation moves with the behaviour it describes** — A diff that adds, renames or removes a script, environment variable, configuration path, route, workflow or documented behaviour updates every document that mentions it in the same diff.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], [2], project: @decision
- **[DOCS-NUMBERS-MATCH-SOURCE] Stated numbers and ranges match the source** — Every number stated in maintained prose equals the value recomputed from the configuration or content it describes, and no stale range or major version remains.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2]

## Decision records

- **[DOCS-DECISION-RECORD-PROTOCOL] Decision records follow the documented protocol** — Every audit decision section is the last H2 of its document, opens with the documented protocol intro line, and each entry follows the documented dated entry format and required fields.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], project: @decision
- **[DOCS-DECISION-RECORDS-SHOW-REASONING] Decision records show reasoning** — Every documented decision outside an audit decision section states its date or originating issue, the decision, the rationale and its consequences, every audit decision entry follows the record template of its decision document, and decisions that constrain architecture or product behaviour record at least two considered options with their trade-offs.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5]
- **[DOCS-DECISIONS-AMENDED-CODE-CHANGE] Documented decisions are amended with the code change** — A diff that changes code or configuration so that a documented decision no longer holds updates the record in the same diff, marks it superseded, revised or removed and leaves no document contradicting the code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], project: @decision
- **[DOCS-AIM-DECISION-INDEX-NAVIGABLE] Decisions are listed in one navigable index** — A single index lists every recorded decision with its status and date and links each record, each following a standard dated template, and superseded records stay and link their successors.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [5], [6], project: @decision

## Sources

[1] GitHub Docs — Creating a default community health file: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file (fetched 2026-11-04)
[2] Diátaxis — Towards a theory of quality in documentation: https://diataxis.fr/quality/ (fetched 2026-11-04)
[3] GitHub Docs: About the repository README file — https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes — fetched 2026-10-31 (undated live docs)
[4] OpenSSF Best Practices — Passing criteria: https://www.bestpractices.dev/en/criteria/0 (fetched 2026-11-04)
[5] ADR Templates (Nygard, MADR 4.0.0): https://adr.github.io/adr-templates/ (fetched 2026-11-04)
[6] ADR GitHub organization — homepage — https://adr.github.io/ — fetched 2026-10-31 (current)
