# Acceptance-test conventions

This file is the shared acceptance-test audit contract. The repository's own acceptance-test convention guide (for example `docs/acceptance-tests.md` or `docs/acceptance-testing.md`) stays the source of truth for conventions; repository-specific classification tables, rule tags and established patterns are owned by the consuming repository's `goat-rulebook/` overlay and appended to this file as a thin index pointing to that guide. This central contract never duplicates repository-specific acceptance-test conventions or repository guide prose.

## 1. Purpose and triggers

Load this file when:

- final-reviewer reviews a diff that adds or modifies anything under the acceptance-test tree or any `.feature` file;
- the `lint-acceptance-tests` command runs;
- plan-writer or implementer plans or writes `.feature` files, step definitions, fixtures, payloads or acceptance support code;
- gatekeeper fixes a failing acceptance gate and needs the repository's conventions.

## 2. Static analysis only

Acceptance-test convention auditing is static analysis. Never execute acceptance tests, builds, browsers or servers from the review or lint flow.

Execution semantics belong to `gates.md`: during fix loops re-runs are scoped only with `--tags "<tag>"` matching the modified scenarios (never by feature/file path and never untagged during fix loops); the final acceptance `qualityGate` step runs the full untagged suite; build first when artifacts may be stale.

## 3. Applying the repository checklist

1. Determine the acceptance files in scope from the changed paths; classify each with the repository overlay's classification table applied in order (first match wins).
2. Apply the overlay's universal checks plus the per-type block selected by the file type (feature files, step definitions, data tables, fixture sets, payloads, step/support helpers — the exact types and tags are owned by the repository overlay).
3. Honor the overlay's **Established patterns — do NOT flag** list; read paired files (for example step definitions for a feature, or support helpers) where the overlay requires it.

## 4. Reporting violations

- Record each violation with its rule tag and line number(s); collapse multiple occurrences of the same rule in one file into one entry listing all lines.
- Report format: `` `[tag]` `file:line` — expected pattern ``.
- Established patterns are authoritative and never reported as violations or warnings.
- When static evidence is insufficient to decide whether a rule applies, report `⚠️ manual review` instead of a hard violation.

## 5. Review impact

Any acceptance-test rule-tag violation blocks merge per the `review.md` verdict gate. final-reviewer reports it as a discrete triageable finding with severity, rule tag and `file:line`.

## 6. Fix discipline

- Approved fixes preserve scenario intent, coverage and assertions; never delete or disable scenarios, remove assertions, add skipped scenarios, or weaken fixture/payload/step checks to make a gate pass.
- Never change tags or scenario scope merely to dodge execution or auditing; tag changes follow the repository's tagging conventions.
- Scenario code, fixtures and payloads must not contain real secrets, credentials or production data.
- Plan and implementation steps containing acceptance-test code must satisfy the repository checklist before the step is written; a step violating a rule tag must not be written.

## 7. Ownership and amendments

- Repository-specific classification tables, rule tags, established patterns and amendments live in the consuming repository's committed `goat-rulebook/` overlay under its normal change cycle.
- Shared contract changes are reworked upstream in `antoinezanardi/goat-it-agents`.
- A repository without an acceptance-test suite states non-applicability in its overlay instead of inventing tags.
- Never edit `.opencode/goat-rulebook/**` directly; it is generated managed output.
