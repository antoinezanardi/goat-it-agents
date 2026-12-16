# Unit-test conventions

This file is the shared unit-test audit contract. The repository's own unit-test convention guide (for example `docs/unit-tests.md` or `docs/unit-testing.md`) stays the source of truth for conventions; repository-specific classification tables, rule tags and established patterns are owned by the consuming repository's `goat-rulebook/` overlay and appended to this file as a thin index pointing to that guide. This central contract never duplicates repository-specific test conventions or repository guide prose.

## 1. Purpose and triggers

Load this file when:

- final-reviewer reviews a diff that adds or modifies any unit-test spec, faketory, mock or test-setup registration;
- the `lint-unit-tests` command runs;
- plan-writer or implementer writes or plans unit-test steps;
- gatekeeper fixes a failing unit-test gate and needs the repository's test conventions.

## 2. Static analysis only

Unit-test convention auditing is static analysis. Never execute tests, coverage, mutation or build commands from the review or lint flow — execution belongs to the quality gates defined in `gates.md` and is owned by the gatekeeper.

## 3. Applying the repository checklist

1. Determine the spec files in scope: for a source path use its spec location per the repository overlay; for a spec path audit that spec; with no paths, scope per the overlay's rules.
2. Classify each spec file using the repository overlay's classification table, applied in order, first match wins.
3. Apply the overlay's universal checks plus the per-type block selected by the file type (and the established-patterns list to exclude accepted conventions).
4. Read the paired source file where the overlay requires it (for example to verify rendered strings, props or emitted events).

## 4. Reporting violations

- Record each violation with its rule tag and line number(s).
- Multiple occurrences of the same rule in one file collapse into one entry listing all lines.
- Report format: `` `[tag]` `file:line` — expected pattern ``.
- Entries under **Established patterns — do NOT flag** are authoritative conventions: never report them as violations or warnings.
- When static evidence is insufficient to decide whether a rule applies, report `⚠️ manual review` instead of a hard violation.

## 5. Review impact

Any unit-test rule-tag violation blocks merge per the `review.md` verdict gate. final-reviewer reports it as a discrete triageable finding with severity, rule tag and `file:line`.

## 6. Fix discipline

- Approved fixes preserve the test's intent, worthiness and assertions.
- Never delete or weaken assertions, add `xit`/`it.skip`/`describe.skip`, lower coverage or mutation thresholds, or weaken mocks/setup to make a gate pass.
- Plan and implementation steps containing unit-test code must satisfy the repository checklist before the step is written; a step violating a rule tag must not be written.
- Fixtures and faketories must not look like real secrets or credentials.

## 7. Ownership and amendments

- Repository-specific classification tables, rule tags, established patterns and amendments live in the consuming repository's committed `goat-rulebook/` overlay under its normal change cycle.
- Shared contract changes are reworked upstream in `antoinezanardi/goat-it-agents`.
- A repository without a unit-test suite states non-applicability in its overlay instead of inventing tags.
- Never edit `.opencode/goat-rulebook/**` directly; it is generated managed output.
