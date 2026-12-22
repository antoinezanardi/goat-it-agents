"""Unit tests for compose_audit_packs.py. Run: python3 -m unittest discover -s scripts/rulebook"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import compose_audit_packs

PACK_REFERENCE = """# SEC — Application security

Scope prose.

## Contents

- [1. Access](#1-access)
- [Sources](#sources)

## 1. Access

- **[SEC-PACK-ONLY] Pack only** — Every pack thing holds.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**` · Src: [1], project: docs/security.md

## Sources

[1] Shared — https://example.org/shared (fetched 2026-01-01)
"""

MODULE = """# SEC — core module

## Secrets

- **[SEC-NO-SECRETS] No secrets** — Every secret follows the documented policy.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Src: [1], [2], project: @decision

## Access

- **[SEC-SHARED-ACCESS] Shared access** — Every access is explicit.
  Evidence: `command` · Diff: ✗ · Severity: high · Src: [2]

## Sources

[1] Other — https://example.org/other (fetched 2026-02-01)
[2] Shared newer — https://example.org/shared (fetched 2026-03-01)
"""

SLUG = "demo"
MANIFEST_PATH = f"goat-rulebook/packs/{SLUG}/manifest.json"
REFERENCE_PATH = f"goat-rulebook/packs/{SLUG}/audit/references/sec-security.md"
POINTERS_PATH = f"goat-rulebook/packs/{SLUG}/audit/pointers.json"
MODULE_PATH = "goat-rulebook/shared/audit/modules/core/sec.md"


def manifest(modules=("core",), exclusions=None, version=2):
    audit = {
        "modules": list(modules),
        "categories": [{
            "code": "SEC",
            "reference": f"packs/{SLUG}/audit/references/sec-security.md",
            "decisionDocs": ["docs/security.md", "docs/secrets.md"],
        }],
    }
    if exclusions:
        audit["moduleExclusions"] = exclusions
    return json.dumps({"schemaVersion": version, "audit": audit})


def pointers(checks=None):
    return json.dumps({"schemaVersion": 1, "checks": checks or {}})


class Fixture(unittest.TestCase):
    def setUp(self):
        self.files = {
            MANIFEST_PATH: manifest(),
            REFERENCE_PATH: PACK_REFERENCE,
            POINTERS_PATH: pointers({"SEC-NO-SECRETS": {"look": ["env/**"], "projectDocs": ["docs/secrets.md"]}}),
            MODULE_PATH: MODULE,
        }

    def reader(self, files=None):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        for path, text in (self.files if files is None else files).items():
            target = Path(directory.name) / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        return compose_audit_packs.FsReader(directory.name)

    def composed(self):
        errors, reader = [], self.reader()
        result = compose_audit_packs.compose_pack(reader, SLUG, compose_audit_packs.load_modules(reader, errors), errors)
        self.assertEqual([], errors)
        return compose_audit_packs.render(result[0]["data"])

    def assert_error(self, fragment):
        errors, _ = compose_audit_packs.verify(self.reader())
        self.assertTrue(any(fragment in error for error in errors), f"{fragment!r} not in {errors}")

    def replace(self, path, old, new):
        self.assertIn(old, self.files[path])
        self.files[path] = self.files[path].replace(old, new, 1)


class CompositionTest(Fixture):
    def test_valid_fixture_verifies(self):
        errors, totals = compose_audit_packs.verify(self.reader())
        self.assertEqual([], errors)
        self.assertEqual({SLUG: (3, 1)}, totals)

    def test_sections_merge_by_title_with_module_checks_first(self):
        output = self.composed()
        self.assertIn("- [1. Secrets](#1-secrets)\n- [2. Access](#2-access)\n- [Sources](#sources)", output)
        self.assertLess(output.index("SEC-SHARED-ACCESS"), output.index("SEC-PACK-ONLY"))
        self.assertEqual(1, output.count("## 2. Access"))
        self.assertIn("Scope prose.", output)

    def test_sources_dedupe_by_url_keeping_latest_and_renumber(self):
        output = self.composed()
        self.assertIn(
            "[1] Other — https://example.org/other (fetched 2026-02-01)\n"
            "[2] Shared newer — https://example.org/shared (fetched 2026-03-01)\n",
            output,
        )
        self.assertNotIn("2026-01-01", output)
        self.assertIn("Look: `src/**` · Src: [2], project: docs/security.md", output)

    def test_pointers_insert_look_and_resolve_decision(self):
        self.assertIn(
            "Severity: critical · Look: `env/**` · Src: [1], [2], project: docs/secrets.md", self.composed()
        )

    def test_decision_defaults_to_first_decision_doc(self):
        self.files[POINTERS_PATH] = pointers()
        self.assertIn("Severity: critical · Src: [1], [2], project: docs/security.md", self.composed())

    def test_pack_without_modules_is_unchanged(self):
        self.files[MANIFEST_PATH] = manifest(modules=())
        self.files[POINTERS_PATH] = pointers()
        self.assertEqual(PACK_REFERENCE, self.composed())

    def test_excluded_code_is_skipped(self):
        self.files["goat-rulebook/shared/audit/modules/github/cicd.md"] = (
            "# CICD — github module\n\n## Rules\n\n- **[CICD-RULESET] Ruleset** — Every branch is protected.\n"
            "  Evidence: `command` · Diff: ✗ · Severity: high · Src: project: @decision\n"
        )
        self.files[MANIFEST_PATH] = manifest(modules=("core", "github"))
        self.assert_error("github/cicd.md has no pack category and no exclusion")
        self.files[MANIFEST_PATH] = manifest(modules=("core", "github"), exclusions={"github": ["CICD"]})
        self.assertNotIn("CICD-RULESET", self.composed())

    def test_check_text_citations_are_renumbered(self):
        self.replace(REFERENCE_PATH, "Every pack thing holds.", "Every pack thing holds with [1].")
        output = self.composed()
        self.assertIn("Every pack thing holds with [2].", output)
        self.assertNotIn("Every pack thing holds with [1].", output)
        result, errors = compose_audit_packs.inventory(self.reader(), SLUG)
        self.assertEqual([], errors)
        check = next(check for check in result["checks"] if check["id"] == "SEC-PACK-ONLY")
        self.assertEqual("Every pack thing holds with [2].", check["criterion"])

    def test_check_title_citations_are_renumbered(self):
        self.replace(REFERENCE_PATH, "Pack only", "Pack [1] only")
        output = self.composed()
        self.assertIn("**[SEC-PACK-ONLY] Pack [2] only**", output)
        self.assertNotIn("Pack [1] only", output)

    def test_check_text_citations_are_renumbered_before_verified_tags(self):
        self.files["goat-rulebook/shared/audit/modules/docs/sec.md"] = (
            "# SEC — docs module\n\n## Access\n\n"
            "- **[SEC-DOCS-ACCESS] Docs access** — Docs criterion cites [1].\n"
            "  Evidence: `static` · Diff: ✗ · Severity: low · Src: [1], project: @decision\n\n"
            "## Sources\n\n[1] Docs source — https://example.org/docs (fetched 2026-01-01)\n"
        )
        self.files[MANIFEST_PATH] = manifest(modules=("core", "docs"))
        self.files[POINTERS_PATH] = pointers({"SEC-DOCS-ACCESS": {"verified": ["lib 1.2"]}})
        self.assertEqual([], compose_audit_packs.verify(self.reader())[0])
        self.assertIn("Docs criterion cites [3] (verified: lib 1.2).", self.composed())


class VerifyFailureTest(Fixture):
    def test_attribute_format(self):
        self.replace(REFERENCE_PATH, "Severity: medium", "Severity: urgent")
        self.assert_error("unknown Severity")

    def test_unparsable_check(self):
        self.replace(REFERENCE_PATH, " · Diff: ✓", "")
        self.assert_error("unparsable check")

    def test_diff_requires_static(self):
        self.replace(MODULE_PATH, "Diff: ✗", "Diff: ✓")
        self.assert_error("Diff ✓ requires static evidence")

    def test_duplicate_id(self):
        self.replace(REFERENCE_PATH, "SEC-PACK-ONLY", "SEC-NO-SECRETS")
        self.assert_error("duplicate check SEC-NO-SECRETS")

    def test_unresolved_source(self):
        self.replace(REFERENCE_PATH, "Src: [1]", "Src: [9]")
        self.assert_error("unresolved source [9]")

    def test_unused_source(self):
        self.replace(MODULE_PATH, "Src: [1], [2]", "Src: [2]")
        self.assert_error("unused source [1]")

    def test_unresolved_source_in_preamble(self):
        self.replace(REFERENCE_PATH, "Scope prose.", "Scope prose.\n\nSee [9].")
        self.assert_error("unresolved source [9]")

    def test_unresolved_source_in_section_prose(self):
        self.replace(REFERENCE_PATH, "## Sources", "See [9].\n\n## Sources")
        self.assert_error("unresolved source [9]")

    def test_unresolved_source_in_check_criterion(self):
        self.replace(REFERENCE_PATH, "Every pack thing holds.", "Every pack thing holds per [9].")
        self.assert_error("SEC-PACK-ONLY: unresolved source [9]")

    def test_unresolved_source_in_check_title(self):
        self.replace(REFERENCE_PATH, "Pack only**", "Pack only [9]**")
        self.assert_error("SEC-PACK-ONLY: unresolved source [9]")

    def test_non_object_pointers_json(self):
        self.files[POINTERS_PATH] = "null"
        self.assert_error("JSON document must be an object")

    def test_non_object_manifest_json(self):
        self.files[MANIFEST_PATH] = "null"
        self.assert_error("JSON document must be an object")

    def test_pointer_for_unknown_or_pack_check(self):
        self.files[POINTERS_PATH] = pointers({"SEC-PACK-ONLY": {"look": ["src/**"]}})
        self.assert_error("is not a shared check")

    def test_pointer_shape(self):
        self.files[POINTERS_PATH] = pointers({"SEC-NO-SECRETS": {"paths": ["src/**"]}})
        self.assert_error("invalid entry")

    def test_pointer_doc_must_be_a_decision_doc(self):
        self.files[POINTERS_PATH] = pointers({"SEC-NO-SECRETS": {"projectDocs": ["docs/other.md"]}})
        self.assert_error("missing from the category decisionDocs")

    def test_module_path(self):
        self.replace(MODULE_PATH, "Every access is explicit.", "Every access in `src/auth/**` is explicit.")
        self.assert_error("literal repository path")

    def test_scripts_module_may_name_its_root_folder_only(self):
        path = "goat-rulebook/shared/audit/modules/scripts/sec.md"
        self.files[path] = (
            "# SEC — scripts module\n\n## Automation\n\n- **[SEC-SCRIPT-ROOT] Root** — Scripts live in the root `scripts/` folder.\n"
            "  Evidence: `static` · Diff: ✓ · Severity: low · Src: project: @decision\n"
        )
        self.files[MANIFEST_PATH] = manifest(modules=("core", "scripts"))
        errors, _ = compose_audit_packs.verify(self.reader())
        self.assertEqual([], errors)
        self.replace(path, "`scripts/`", "`scripts/ci/run.sh`")
        self.assert_error("literal repository path")

    def test_module_literal_project_doc(self):
        self.replace(MODULE_PATH, "project: @decision", "project: docs/security.md")
        self.assert_error("only `project: @decision` is allowed")

    def test_module_look(self):
        self.replace(MODULE_PATH, "Severity: high · ", "Severity: high · Look: `x` · ")
        self.assert_error("`Look` is forbidden")

    def test_manifest_version(self):
        self.files[MANIFEST_PATH] = manifest(version=1)
        self.assert_error("schemaVersion 2")

    def test_project_docs_must_be_ascii(self):
        self.files[POINTERS_PATH] = pointers({"SEC-NO-SECRETS": {"projectDocs": ["docs/résumé.md"]}})
        self.assert_error("invalid entry")

    def test_citation_in_heading_is_rejected(self):
        self.replace(REFERENCE_PATH, "## 1. Access", "## 1. Access [9]")
        self.assert_error("citations are not allowed in headings")

    def test_citation_in_title_is_rejected(self):
        self.replace(REFERENCE_PATH, "# SEC — Application security", "# SEC — Application security [9]")
        self.assert_error("citations are not allowed in headings")

    def test_nested_manifest_shape_errors(self):
        cases = [
            ({"schemaVersion": 2, "audit": None}, "manifest: audit must be an object"),
            ({"schemaVersion": 2, "audit": {"modules": [], "categories": None}}, "manifest: audit.categories must be a list of objects"),
            ({"schemaVersion": 2, "audit": {"modules": [], "categories": [None]}}, "manifest: audit.categories must be a list of objects"),
            ({"schemaVersion": 2, "audit": {"modules": [], "moduleExclusions": None, "categories": []}}, "manifest: audit.moduleExclusions must map module names to category code lists"),
            ({"schemaVersion": 2, "audit": {"modules": "core", "categories": []}}, "manifest: audit.modules must be a list of strings"),
        ]
        for data, message in cases:
            self.files[MANIFEST_PATH] = json.dumps(data)
            self.assert_error(message)

    def test_invalid_references_are_rejected(self):
        for value in ("docs/a b.md", "/abs/path", "docs//a"):
            self.files[POINTERS_PATH] = pointers({"SEC-NO-SECRETS": {"references": [value]}})
            self.assert_error("invalid entry")


class CompareTest(Fixture):
    HEADER = "\t".join(compose_audit_packs.MAP_HEADER) + "\n"

    def run_compare(self, rows=""):
        old = dict(self.files, **{MANIFEST_PATH: manifest(modules=()), POINTERS_PATH: pointers()})
        return compose_audit_packs.compare(self.reader(old), self.reader(), self.HEADER + rows)

    def test_unchanged_ids_need_no_row_and_gained_checks_are_listed(self):
        errors, gained = self.run_compare()
        self.assertEqual([], errors)
        self.assertEqual({SLUG: ["SEC-NO-SECRETS", "SEC-SHARED-ACCESS"]}, gained)

    def merge_pack_check(self, successor, severity, core):
        self.before = dict(self.files, **{MANIFEST_PATH: manifest(modules=()), POINTERS_PATH: pointers()})
        self.files[REFERENCE_PATH] = "# SEC — Application security\n"
        row = f"{SLUG}\tSEC-PACK-ONLY\tmerged\t{successor}\tcore\tmedium\t{severity}\t\t{core}\n"
        return compose_audit_packs.compare(self.reader(self.before), self.reader(), self.HEADER + row)

    def test_merged_check_with_row(self):
        errors, gained = self.merge_pack_check("SEC-SHARED-ACCESS", "high", "")
        self.assertEqual([], errors)
        self.assertEqual({SLUG: ["SEC-NO-SECRETS"]}, gained)

    def test_missing_successor(self):
        errors, _ = self.merge_pack_check("SEC-GONE", "high", "")
        self.assertTrue(any("successor SEC-GONE does not exist" in error for error in errors), errors)

    def test_dropped_check_without_row(self):
        old = self.reader(dict(self.files, **{MANIFEST_PATH: manifest(modules=())}))
        self.files[REFERENCE_PATH] = "# SEC — Application security\n"
        errors, _ = compose_audit_packs.compare(old, self.reader(), self.HEADER)
        self.assertTrue(any("unaccounted" in error for error in errors), errors)

    def test_downgrade(self):
        old = self.reader(dict(self.files, **{MANIFEST_PATH: manifest(modules=())}))
        self.replace(REFERENCE_PATH, "Severity: medium", "Severity: low")
        errors, _ = compose_audit_packs.compare(old, self.reader(), self.HEADER)
        self.assertTrue(any("severity downgrade" in error for error in errors), errors)


class PointerExtrasTest(Fixture):
    def test_section_references_and_verified_tags_are_composed(self):
        self.files[POINTERS_PATH] = pointers({"SEC-NO-SECRETS": {
            "projectDocs": ["docs/secrets.md §2.1"], "references": ["package.json"], "verified": ["lib 1.2"],
        }})
        output = self.composed()
        self.assertIn("Every secret follows the documented policy (verified: lib 1.2).\n", output)
        self.assertIn("project: docs/secrets.md §2.1, project: package.json", output)
        self.assertEqual([], compose_audit_packs.verify(self.reader())[0])

    def test_verified_entries_extend_an_existing_tag(self):
        self.replace(MODULE_PATH, "Every access is explicit.", "Every access is explicit (verified: a 1).")
        self.files[POINTERS_PATH] = pointers({"SEC-SHARED-ACCESS": {"verified": ["b 2"]}})
        self.assertIn("Every access is explicit (verified: a 1; b 2).\n", self.composed())

    def test_extensionless_references_are_allowed(self):
        self.files[POINTERS_PATH] = pointers({"SEC-NO-SECRETS": {
            "references": ["Makefile", "Dockerfile", "docs/guide.md §2"],
        }})
        self.assertEqual([], compose_audit_packs.verify(self.reader())[0])
        output = self.composed()
        self.assertIn("project: Makefile", output)
        self.assertIn("project: Dockerfile", output)
        self.assertIn("project: docs/guide.md §2", output)


class GlobalIdTest(Fixture):
    def test_module_ids_are_unique_across_modules(self):
        self.files["goat-rulebook/shared/audit/modules/github/sec.md"] = MODULE.replace("core module", "github module")
        self.assert_error("SEC-NO-SECRETS is already defined in")

    def test_pack_check_cannot_reuse_the_id_of_an_unused_module(self):
        self.files["goat-rulebook/shared/audit/modules/github/sec.md"] = (
            MODULE.replace("core module", "github module")
            .replace("SEC-NO-SECRETS", "SEC-PACK-ONLY")
            .replace("SEC-SHARED-ACCESS", "SEC-OTHER-ACCESS")
        )
        self.assert_error("SEC-PACK-ONLY is already defined in")


class ManifestErrorTest(Fixture):
    def test_missing_or_empty_category_keys_are_reported(self):
        for key, value in (("decisionDocs", []), ("decisionDocs", None), ("reference", "")):
            data = json.loads(manifest())
            if value is None:
                del data["audit"]["categories"][0][key]
            else:
                data["audit"]["categories"][0][key] = value
            self.files[MANIFEST_PATH] = json.dumps(data)
            self.assert_error(f"category SEC has no {key}")

    def test_module_exclusion_errors(self):
        self.files[MANIFEST_PATH] = manifest(exclusions={"github": ["CICD"]})
        self.assert_error("exclusion github/CICD matches no fragment of a used module")
        self.files[MANIFEST_PATH] = manifest(exclusions={"core": ["SEC"]})
        self.assert_error("exclusion core/SEC targets a pack category")


class MapParsingTest(unittest.TestCase):
    HEADER = "\t".join(compose_audit_packs.MAP_HEADER)

    def errors(self, text):
        errors = []
        compose_audit_packs.load_map(text, errors)
        return errors

    def test_bad_header(self):
        self.assertIn("map: header must be", self.errors("pack\told_id\n")[0])

    def test_wrong_cell_count(self):
        self.assertIn("expected 9 tab-separated cells, got 2", self.errors(f"{self.HEADER}\na\tb\n")[0])

    def test_duplicate_row(self):
        row = "\t".join(["demo", "SEC-A", "kept", "SEC-A", "pack", "low", "low", "", ""])
        self.assertIn("duplicate row for demo SEC-A", self.errors(f"{self.HEADER}\n{row}\n{row}\n")[0])


class CliTest(Fixture):
    def run_cli(self, *args, files=None):
        root = self.reader(files).root
        script = Path(compose_audit_packs.__file__).resolve()
        return subprocess.run(
            [sys.executable, str(script), "--root", str(root), *args], capture_output=True, encoding="utf-8"
        ), root

    def test_verify_succeeds_and_fails(self):
        result, _ = self.run_cli("verify")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("demo: 3 checks, 1 Core", result.stdout)
        self.replace(REFERENCE_PATH, "Src: [1]", "Src: [9]")
        result, _ = self.run_cli("verify")
        self.assertEqual(1, result.returncode)
        self.assertIn("unresolved source [9]", result.stderr)

    def test_compose_writes_references(self):
        out = tempfile.TemporaryDirectory()
        self.addCleanup(out.cleanup)
        result, _ = self.run_cli("compose", "--pack", SLUG, "--out", out.name)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("SEC-NO-SECRETS", (Path(out.name) / "sec-security.md").read_text(encoding="utf-8"))

    def test_inventory_and_unknown_pack(self):
        result, _ = self.run_cli("inventory", "--pack", SLUG)
        self.assertEqual({"checks": 3, "core": 1}, json.loads(result.stdout)["totals"])
        result, _ = self.run_cli("inventory", "--pack", "absent")
        self.assertEqual(1, result.returncode)
        self.assertIn("unknown pack: absent", result.stderr)

    def test_compare_reports_unknown_ref(self):
        result, _ = self.run_cli("compare", "--baseline", "no-such-ref", "--map", "map.tsv")
        self.assertEqual(1, result.returncode)
        self.assertNotIn("Traceback", result.stderr)

    def test_empty_decision_docs_fail_without_traceback(self):
        data = json.loads(manifest())
        data["audit"]["categories"][0]["decisionDocs"] = []
        self.files[MANIFEST_PATH] = json.dumps(data)
        result, _ = self.run_cli("verify")
        self.assertEqual(1, result.returncode)
        self.assertNotIn("Traceback", result.stderr)

    def test_non_object_manifest_fails_without_traceback(self):
        self.files[MANIFEST_PATH] = "[]"
        result, _ = self.run_cli("verify")
        self.assertEqual(1, result.returncode)
        self.assertIn("JSON document must be an object", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_nested_malformed_manifest_fails_without_traceback(self):
        data = json.loads(manifest())
        data["audit"] = None
        self.files[MANIFEST_PATH] = json.dumps(data)
        result, _ = self.run_cli("verify")
        self.assertEqual(1, result.returncode)
        self.assertNotIn("Traceback", result.stderr)


class GitReaderTest(unittest.TestCase):
    def test_reads_and_lists_from_a_root_below_the_git_top_level(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / "nested"
        (root / "docs").mkdir(parents=True)
        (root / "docs" / "a.md").write_text("baseline", encoding="utf-8")

        def git(*args):
            identity = ["-c", "user.name=test", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false"]
            result = subprocess.run(
                ["git", *identity, *args], cwd=directory.name, capture_output=True, encoding="utf-8", check=True
            )
            return result.stdout.strip()

        git("init", "--quiet")
        git("add", "nested")
        commit = git("commit-tree", git("write-tree"), "-m", "baseline")
        reader = compose_audit_packs.GitReader(root, commit)
        self.assertEqual("baseline", reader.read("docs/a.md"))
        self.assertEqual(["a.md"], reader.listdir("docs"))

    def test_branch_ref_is_resolved_once(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "docs").mkdir(parents=True)
        (root / "docs" / "a.md").write_text("first", encoding="utf-8")

        def git(*args):
            identity = ["-c", "user.name=test", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false"]
            result = subprocess.run(
                ["git", *identity, *args], cwd=directory.name, capture_output=True, encoding="utf-8", check=True
            )
            return result.stdout.strip()

        git("init", "--quiet")
        git("add", "docs/a.md")
        first = git("commit-tree", git("write-tree"), "-m", "first")
        git("update-ref", "refs/heads/moving", first)
        reader = compose_audit_packs.GitReader(root, "moving")
        (root / "docs" / "a.md").write_text("second", encoding="utf-8")
        git("add", "docs/a.md")
        second = git("commit-tree", git("write-tree"), "-m", "second")
        git("update-ref", "refs/heads/moving", second)
        self.assertEqual(first, reader.ref)
        self.assertEqual("first", reader.read("docs/a.md"))
        self.assertEqual(["a.md"], reader.listdir("docs"))


if __name__ == "__main__":
    unittest.main()
