#!/usr/bin/env python3
"""Compose, verify, inventory and compare Goat Audit packs from shared topic modules.

Stdlib only. Usage from the repository root:

    python3 scripts/rulebook/compose_audit_packs.py [--root <dir>] verify
    python3 scripts/rulebook/compose_audit_packs.py [--root <dir>] compose --pack <slug> --out <dir>
    python3 scripts/rulebook/compose_audit_packs.py [--root <dir>] inventory --pack <slug>
    python3 scripts/rulebook/compose_audit_packs.py [--root <dir>] compare --baseline <git-ref> --map <tsv>

Commands:
    verify     validate every module and pack and report check and Core totals
    compose    write the composed category references of one pack to a directory
    inventory  print one pack's composed checks and totals as JSON
    compare    validate a migration map against a git baseline and list gained checks

The contract and validation rules are documented in goat-rulebook/README.md.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RULEBOOK = "goat-rulebook"
MODULES_DIR = f"{RULEBOOK}/shared/audit/modules"
PACKS_DIR = f"{RULEBOOK}/packs"
MODULES = (
    "core", "github", "ci-cd", "node-pnpm", "typescript", "container-image", "http-server", "nuxt",
    "web-ui", "web-i18n", "a11y", "i18n", "testing", "zod", "sentry", "docs", "agent-tooling", "scripts",
    "broker", "sonarcloud",
)
# Modules that apply to every repository kind: their category codes must exist in every pack.
UNIVERSAL_MODULES = ("core", "docs")
SEVERITIES = ("info", "low", "medium", "high", "critical")
EVIDENCE = ("static", "artifact", "command", "runtime", "manual")
MAP_HEADER = (
    "pack", "old_id", "outcome", "new_ids", "location",
    "old_severity", "new_severity", "old_core", "new_core",
)
OUTCOMES = ("kept", "moved", "merged", "renamed", "split")
DECISION = "@decision"
POINTER_PATTERNS = {
    "look": r"[^`\n]+",
    # An optional `§x.y` suffix names the section of the decision document.
    "projectDocs": r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*\.md( §[^,`·\n]+)?",
    # Further `project:` sources of a check; not decision documents.
    "references": r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*(\.[A-Za-z0-9]+)?( §[^,`·\n]+)?",
    "verified": r"[^()\n]+",
}
SCRIPTS_ROOT_RE = re.compile(r"(?<![\w./-])scripts/(?![\w.*{\[(-])")
VERIFIED_TAIL_RE = re.compile(r"\(verified: ([^()]*)\)\.?$")

TITLE_RE = re.compile(r"^# ([A-Z][A-Z0-9]{1,7}) — (.+)$")
CHECK_RE = re.compile(r"^- \*\*\[([A-Z][A-Z0-9]{1,7}-[A-Z0-9]+(?:-[A-Z0-9]+)*)\] (.+?)\*\* — (.+)$")
ATTR_RE = re.compile(
    r"^  Evidence: `(?P<evidence>[a-z]+)` · Diff: (?P<diff>✓|✗) · (?P<core>Core: ✓ · )?"
    r"Severity: (?P<severity>[a-z]+) · (?:Look: (?P<look>`[^`]+`(?:, `[^`]+`)*) · )?Src: (?P<src>.+)$"
)
SRC_ITEM_RE = re.compile(r"^(\[\d+\]|project: \S.*)$")
SOURCE_RE = re.compile(r"^\[(\d+)\] (.+)$")
CITATION_RE = re.compile(r"\[(\d+)\]")
URL_RE = re.compile(r"https?://[^\s)>]+")
FETCHED_RE = re.compile(r"fetched (\d{4}-\d{2}-\d{2})")
SECTION_NUMBER_RE = re.compile(r"^\d+\.\s+")
REPO_DIRS = (
    "docs", "src", "app", "server", "shared", "tests", "scripts", "configs", "docker", "env", "envs",
    "packages", "migrations", "content", "public", "goat-rulebook", r"\.github", r"\.opencode", r"\.husky",
)
PATH_RES = (
    re.compile(r"(?<![\w./-])(?:" + "|".join(REPO_DIRS) + r")/[\w.*{}\[\]()-]*"),
    re.compile(r"(?<![\w./-])[\w.-]+/[\w./*-]*\.(?:md|ts|js|mjs|cjs|json|jsonc|yaml|yml|vue|sh|toml|css)\b"),
    re.compile(r"\*\*/|/\*\*"),
)


class FsReader:
    """Reads repository files from a working tree."""

    def __init__(self, root):
        self.root = Path(root)

    def read(self, path):
        file = self.root / path
        return file.read_text(encoding="utf-8") if file.is_file() else None

    def listdir(self, path):
        directory = self.root / path
        return sorted(entry.name for entry in directory.iterdir()) if directory.is_dir() else []


class GitReader:
    """Reads repository files at a git ref resolved to a commit at construction, without touching the working tree."""

    def __init__(self, root, ref):
        self.root = Path(root)
        resolved = self._git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        if resolved is None:
            raise ValueError(f"unknown git ref: {ref}")
        self.ref = resolved.strip()

    def _git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.root, capture_output=True, encoding="utf-8")
        return result.stdout if result.returncode == 0 else None

    def read(self, path):
        # `./` makes git resolve the path from `root`, like ls-tree does, when root is below the top level.
        return self._git("show", f"{self.ref}:./{path}")

    def listdir(self, path):
        output = self._git("ls-tree", "--name-only", self.ref, f"{path}/")
        return sorted(line.rsplit("/", 1)[-1] for line in (output or "").splitlines())


def blank(item):
    return isinstance(item, str) and not item.strip()


def trim(lines):
    start, end = 0, len(lines)
    while start < end and blank(lines[start]):
        start += 1
    while end > start and blank(lines[end - 1]):
        end -= 1
    return lines[start:end]


def parse_check(title_line, attr_line, where, errors):
    title = CHECK_RE.match(title_line)
    attrs = ATTR_RE.match(attr_line)
    if not title or not attrs:
        errors.append(f"{where}: attribute format: unparsable check: {title_line[:80]}")
        return None
    check = {
        "id": title.group(1),
        "title": title.group(2),
        "criterion": title.group(3),
        "evidence": attrs.group("evidence"),
        "diff": attrs.group("diff") == "✓",
        "core": bool(attrs.group("core")),
        "severity": attrs.group("severity"),
        "look": re.findall(r"`([^`]+)`", attrs.group("look") or ""),
        "src": attrs.group("src").split(", "),
        "title_line": title_line,
    }
    label = f"{where}: {check['id']}"
    if check["evidence"] not in EVIDENCE:
        errors.append(f"{label}: attribute format: unknown Evidence `{check['evidence']}`")
    if check["severity"] not in SEVERITIES:
        errors.append(f"{label}: attribute format: unknown Severity `{check['severity']}`")
    if check["diff"] and check["evidence"] != "static":
        errors.append(f"{label}: attribute format: Diff ✓ requires static evidence")
    if not all(SRC_ITEM_RE.match(item) for item in check["src"]):
        errors.append(f"{label}: attribute format: invalid Src `{attrs.group('src')}`")
    return check


def parse_fragment(text, where, errors):
    """Parse a pack reference or module fragment into title, preamble, sections and sources.

    Section bodies are lists whose items are check dicts or verbatim prose lines.
    """
    lines = text.replace("\r\n", "\n").split("\n")
    title = TITLE_RE.match(lines[0]) if lines else None
    if not title:
        errors.append(f"{where}: first line must be `# <CODE> — <name>`")
    if lines and CITATION_RE.search(lines[0]):
        errors.append(f"{where}: title: citations are not allowed in headings")
    fragment = {
        "code": title.group(1) if title else "",
        "name": title.group(2) if title else "",
        "preamble": [],
        "sections": [],
        "sources": {},
    }
    state, section, index = "preamble", None, 1
    while index < len(lines):
        line = lines[index]
        if line.startswith("## "):
            heading = line[3:].strip()
            if CITATION_RE.search(heading):
                errors.append(f"{where}: heading: citations are not allowed in headings: {line[:80]}")
            if heading == "Contents":
                state = "contents"
            elif heading == "Sources":
                state = "sources"
            else:
                state = "section"
                section = (SECTION_NUMBER_RE.sub("", heading), [])
                fragment["sections"].append(section)
        elif line.startswith("- **["):
            attr_line = lines[index + 1] if index + 1 < len(lines) else ""
            check = parse_check(line, attr_line, where, errors)
            if state != "section":
                errors.append(f"{where}: attribute format: check outside a section: {line[:80]}")
            elif check:
                section[1].append(check)
            index += 1 if attr_line.startswith("  ") else 0
        elif line.startswith("  Evidence:"):
            errors.append(f"{where}: attribute format: attribute line without a check title: {line[:80]}")
        elif state == "preamble":
            fragment["preamble"].append(line)
        elif state == "section":
            section[1].append(line)
        elif state == "sources" and line.strip():
            source = SOURCE_RE.match(line)
            if not source:
                errors.append(f"{where}: sources: unparsable source line: {line[:80]}")
            elif int(source.group(1)) in fragment["sources"]:
                errors.append(f"{where}: sources: duplicate source number [{source.group(1)}]")
            else:
                fragment["sources"][int(source.group(1))] = source.group(2)
        index += 1
    fragment["preamble"] = trim(fragment["preamble"])
    fragment["sections"] = [(name, trim(body)) for name, body in fragment["sections"]]
    check_sources(fragment, where, errors)
    return fragment


def fragment_checks(fragment):
    return [item for _, body in fragment["sections"] for item in body if isinstance(item, dict)]


def check_sources(fragment, where, errors):
    cited = set()
    for check in fragment_checks(fragment):
        for item in check["src"]:
            match = CITATION_RE.fullmatch(item)
            if match:
                number = int(match.group(1))
                cited.add(number)
                if number not in fragment["sources"]:
                    errors.append(f"{where}: {check['id']}: unresolved source [{number}]")
        for text in (check["title"], check["criterion"]):
            for number in (int(found) for found in CITATION_RE.findall(text)):
                cited.add(number)
                if number not in fragment["sources"]:
                    errors.append(f"{where}: {check['id']}: unresolved source [{number}]")
    prose = fragment["preamble"] + [
        item for _, body in fragment["sections"] for item in body if isinstance(item, str)
    ]
    for line in prose:
        for number in (int(found) for found in CITATION_RE.findall(line)):
            cited.add(number)
            if number not in fragment["sources"]:
                errors.append(f"{where}: unresolved source [{number}]")
    for number in sorted(set(fragment["sources"]) - cited):
        errors.append(f"{where}: sources: unused source [{number}]")


def check_module_fragment(fragment, text, module, stem, where, errors):
    if fragment["code"] and fragment["code"].lower() != stem:
        errors.append(f"{where}: module: code {fragment['code']} does not match file name {stem}.md")
    if fragment["name"] and fragment["name"] != f"{module} module":
        errors.append(f"{where}: module: title must be `# {stem.upper()} — {module} module`")
    if "Look:" in text:
        errors.append(f"{where}: module: `Look` is forbidden in modules")
    if "## Contents" in text or fragment["preamble"] or any(
        isinstance(item, str) and item.strip() for _, body in fragment["sections"] for item in body
    ):
        errors.append(f"{where}: module: only the title, sections, checks and Sources are allowed")
    for check in fragment_checks(fragment):
        label = f"{where}: {check['id']}"
        if not check["id"].startswith(f"{stem.upper()}-"):
            errors.append(f"{label}: module: ID does not use code {stem.upper()}")
        for item in check["src"]:
            if item.startswith("project:") and item != f"project: {DECISION}":
                errors.append(f"{label}: module: only `project: {DECISION}` is allowed, got `{item}`")
        prose = URL_RE.sub("", f"{check['title']} {check['criterion']}")
        if module == "scripts":
            # The root folder name is part of this module's applicability rule, not a repository path.
            prose = SCRIPTS_ROOT_RE.sub("", prose)
        for pattern in PATH_RES:
            found = pattern.search(prose)
            if found:
                errors.append(f"{label}: module: literal repository path `{found.group(0)}`")
                break


def load_modules(reader, errors):
    """Parse every module fragment: {module: {CODE: fragment}}."""
    modules = {}
    for module in reader.listdir(MODULES_DIR):
        if module.startswith("."):
            continue
        if module not in MODULES:
            errors.append(f"{MODULES_DIR}/{module}: module: unknown module")
            continue
        modules[module] = {}
        for name in reader.listdir(f"{MODULES_DIR}/{module}"):
            where = f"{MODULES_DIR}/{module}/{name}"
            if name.startswith("."):
                continue
            if not re.fullmatch(r"[a-z][a-z0-9]{1,7}\.md", name):
                errors.append(f"{where}: module: file name must be <code>.md in lowercase")
                continue
            text = reader.read(where)
            fragment = parse_fragment(text, where, errors)
            check_module_fragment(fragment, text, module, name[:-3], where, errors)
            modules[module][name[:-3].upper()] = fragment
    return modules


def read_json(reader, path, errors):
    text = reader.read(path)
    if text is None:
        errors.append(f"{path}: missing file")
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        errors.append(f"{path}: invalid JSON: {error}")
        return None
    if not isinstance(data, dict):
        errors.append(f"{path}: JSON document must be an object")
        return None
    return data


def list_packs(reader):
    return [slug for slug in reader.listdir(PACKS_DIR) if reader.read(f"{PACKS_DIR}/{slug}/manifest.json") is not None]


def load_pointers(reader, slug, strict, errors):
    path = f"{PACKS_DIR}/{slug}/audit/pointers.json"
    if not strict and reader.read(path) is None:
        return {}
    data = read_json(reader, path, errors)
    if data is None:
        return {}
    if (
        not isinstance(data, dict)
        or set(data) - {"$schema", "schemaVersion", "checks"}
        or data.get("schemaVersion") != 1
        or not isinstance(data.get("checks"), dict)
    ):
        errors.append(f"{path}: pointers: expected {{schemaVersion: 1, checks: {{}}}}")
        return {}
    checks = {}
    for check_id, entry in data["checks"].items():
        valid = isinstance(entry, dict) and entry and not set(entry) - set(POINTER_PATTERNS)
        for key, values in (entry.items() if valid else ()):
            pattern = POINTER_PATTERNS[key]
            valid = valid and isinstance(values, list) and bool(values) and all(
                isinstance(value, str) and re.fullmatch(pattern, value) for value in values
            )
        if valid:
            checks[check_id] = entry
        else:
            errors.append(f"{path}: pointers: invalid entry for {check_id}")
    return checks


def add_verified(text, entries):
    """Append library versions to a criterion, extending a trailing `(verified: …)` tag when there is one."""
    existing = VERIFIED_TAIL_RE.search(text)
    if existing:
        return f"{text[:existing.start()]}(verified: {'; '.join([existing.group(1), *entries])})."
    return f"{text.removesuffix('.')} (verified: {'; '.join(entries)})."


def merge_category(parts, pointers, default_doc):
    """Merge ordered (origin, fragment) parts of one category; pack part last."""
    sources, keys, mappings = [], {}, []
    for _, fragment in parts:
        mapping = {}
        for number, entry in fragment["sources"].items():
            url = URL_RE.search(entry)
            key = url.group(0) if url else entry
            if key not in keys:
                keys[key] = len(sources)
                sources.append(entry)
            else:
                current, new = FETCHED_RE.search(sources[keys[key]]), FETCHED_RE.search(entry)
                if new and (not current or new.group(1) > current.group(1)):
                    sources[keys[key]] = entry
            mapping[number] = keys[key] + 1
        mappings.append(mapping)

    def renumber(line, mapping):
        return CITATION_RE.sub(lambda match: f"[{mapping.get(int(match.group(1)), match.group(1))}]", line)

    sections = {}
    for (origin, fragment), mapping in zip(parts, mappings):
        for name, body in fragment["sections"]:
            merged = []
            for item in body:
                if isinstance(item, str):
                    merged.append(renumber(item, mapping))
                    continue
                check = dict(item, origin=origin)
                check["title_line"] = renumber(check["title_line"], mapping)
                check["criterion"] = renumber(check["criterion"], mapping)
                pointer = pointers.get(check["id"], {}) if origin != "pack" else {}
                src = []
                for entry in check["src"]:
                    if entry == f"project: {DECISION}" and origin != "pack":
                        src.extend(f"project: {doc}" for doc in pointer.get("projectDocs", [default_doc]))
                    else:
                        src.append(renumber(entry, mapping) if CITATION_RE.fullmatch(entry) else entry)
                check["src"] = src + [f"project: {path}" for path in pointer.get("references", [])]
                if "verified" in pointer:
                    for key in ("title_line", "criterion"):
                        check[key] = add_verified(check[key], pointer["verified"])
                check["look"] = pointer.get("look", check["look"])
                merged.append(check)
            target = sections.setdefault(name, [])
            if target and merged and not (isinstance(target[-1], dict) and isinstance(merged[0], dict)):
                target.append("")
            target.extend(merged)

    pack = parts[-1][1]
    return {
        "code": pack["code"],
        "name": pack["name"],
        "preamble": [renumber(line, mappings[-1]) for line in pack["preamble"]],
        "sections": list(sections.items()),
        "sources": sources,
    }


def anchor(heading):
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def render_check(check):
    attrs = [
        f"Evidence: `{check['evidence']}`",
        f"Diff: {'✓' if check['diff'] else '✗'}",
        *(["Core: ✓"] if check["core"] else []),
        f"Severity: {check['severity']}",
        *([f"Look: {', '.join(f'`{glob}`' for glob in check['look'])}"] if check["look"] else []),
        f"Src: {', '.join(check['src'])}",
    ]
    return [check["title_line"], "  " + " · ".join(attrs)]


def render(category):
    headings = [f"{number}. {name}" for number, (name, _) in enumerate(category["sections"], 1)]
    lines = [f"# {category['code']} — {category['name']}", ""]
    if category["preamble"]:
        lines += [*category["preamble"], ""]
    listed = headings + (["Sources"] if category["sources"] else [])
    lines += ["## Contents", "", *(f"- [{heading}](#{anchor(heading)})" for heading in listed), ""]
    for heading, (_, body) in zip(headings, category["sections"]):
        lines += [f"## {heading}", ""]
        for item in body:
            lines += render_check(item) if isinstance(item, dict) else [item]
        lines.append("")
    if category["sources"]:
        lines += ["## Sources", "", *(f"[{n}] {entry}" for n, entry in enumerate(category["sources"], 1)), ""]
    return "\n".join(lines).rstrip("\n") + "\n"


def compose_pack(reader, slug, modules, errors, strict=True):
    """Compose one pack. `strict` enforces the current manifest and pointers contract (off for baselines)."""
    where = f"{PACKS_DIR}/{slug}/manifest.json"
    manifest = read_json(reader, where, errors)
    if manifest is None:
        return []
    audit = manifest.get("audit")
    if not isinstance(audit, dict):
        errors.append(f"{where}: manifest: audit must be an object")
        return []
    if strict and (manifest.get("schemaVersion") != 2 or "modules" not in audit):
        errors.append(f"{where}: manifest: schemaVersion 2 with audit.modules is required")
    used = audit.get("modules", [])
    if not isinstance(used, list) or not all(isinstance(module, str) for module in used):
        errors.append(f"{where}: manifest: audit.modules must be a list of strings")
        used = []
    exclusions = audit.get("moduleExclusions", {})
    if not isinstance(exclusions, dict) or any(
        not isinstance(module, str)
        or not isinstance(excluded_codes, list)
        or not all(isinstance(code, str) for code in excluded_codes)
        for module, excluded_codes in exclusions.items()
    ):
        errors.append(f"{where}: manifest: audit.moduleExclusions must map module names to category code lists")
        exclusions = {}
    categories = audit.get("categories", [])
    if not isinstance(categories, list) or not all(isinstance(category, dict) for category in categories):
        errors.append(f"{where}: manifest: audit.categories must be a list of objects")
        categories = []
    checked = []
    for category in categories:
        if not isinstance(category.get("code"), str) or not category.get("code"):
            errors.append(f"{where}: manifest: category code is required")
            continue
        checked.append(category)
    categories = checked
    for category in categories:
        for key in ("reference", "decisionDocs"):
            if not category.get(key):
                errors.append(f"{where}: manifest: category {category['code']} has no {key}")
    codes = [category["code"] for category in categories]
    if len(set(codes)) != len(codes):
        errors.append(f"{where}: manifest: duplicate category code")
    categories = [category for category in categories if category.get("reference") and category.get("decisionDocs")]
    if len(set(used)) != len(used):
        errors.append(f"{where}: manifest: duplicate module in audit.modules")
    for module in used:
        if module not in modules:
            errors.append(f"{where}: manifest: module {module} is unknown or has no fragments")
            continue
        for code in modules[module]:
            if code not in codes and code not in exclusions.get(module, []):
                errors.append(f"{where}: manifest: {module}/{code.lower()}.md has no pack category and no exclusion")
    for module, excluded in exclusions.items():
        for code in excluded:
            if module not in used or code not in modules.get(module, {}):
                errors.append(f"{where}: manifest: exclusion {module}/{code} matches no fragment of a used module")
            elif code in codes:
                errors.append(f"{where}: manifest: exclusion {module}/{code} targets a pack category")

    pointers = load_pointers(reader, slug, strict, errors)
    composed, seen, shared, basenames = [], set(), {}, set()
    for category in categories:
        code, reference = category["code"], f"{RULEBOOK}/{category['reference']}"
        text = reader.read(reference)
        if text is None:
            errors.append(f"{reference}: missing reference file")
            continue
        basename = reference.rsplit("/", 1)[-1]
        if basename in basenames:
            errors.append(f"{where}: manifest: duplicate reference basename {basename}")
        basenames.add(basename)
        fragment = parse_fragment(text, reference, errors)
        if fragment["code"] != code:
            errors.append(f"{reference}: title code {fragment['code']} does not match category {code}")
        for check in fragment_checks(fragment):
            if f"project: {DECISION}" in check["src"]:
                errors.append(f"{reference}: {check['id']}: attribute format: {DECISION} is module-only")
        parts = [(module, modules[module][code]) for module in used if code in modules.get(module, {})]
        merged = merge_category([*parts, ("pack", fragment)], pointers, category["decisionDocs"][0])
        for _, body in merged["sections"]:
            for check in (item for item in body if isinstance(item, dict)):
                check_id = check["id"]
                if check_id in seen:
                    errors.append(f"{slug}: unique IDs: duplicate check {check_id}")
                seen.add(check_id)
                if not check_id.startswith(f"{code}-"):
                    errors.append(f"{slug}: unique IDs: {check_id} does not belong to category {code}")
                if check["origin"] != "pack":
                    shared[check_id] = category
        composed.append({"category": code, "basename": basename, "data": merged})

    if strict:
        raw = {
            check["id"]: check
            for module in used
            for fragment in modules.get(module, {}).values()
            for check in fragment_checks(fragment)
        }
        for check_id, pointer in pointers.items():
            label = f"{PACKS_DIR}/{slug}/audit/pointers.json: pointers: {check_id}"
            if check_id not in shared:
                errors.append(f"{label} is not a shared check of this pack")
            elif "projectDocs" in pointer:
                if f"project: {DECISION}" not in raw[check_id]["src"]:
                    errors.append(f"{label} has projectDocs but the check has no `project: {DECISION}`")
                for doc in pointer["projectDocs"]:
                    if doc.split(" §")[0] not in shared[check_id]["decisionDocs"]:
                        errors.append(f"{label}: {doc} is missing from the category decisionDocs")
    return composed


def pack_checks(composed):
    return [
        dict(item, category=entry["category"])
        for entry in composed
        for _, body in entry["data"]["sections"]
        for item in body
        if isinstance(item, dict)
    ]


def check_global_ids(reader, modules, packs, errors):
    """A module check ID is unique across all modules and is never reused by a pack check."""
    owners = {}
    for module, fragments in modules.items():
        for code, fragment in fragments.items():
            for check in fragment_checks(fragment):
                where = f"{MODULES_DIR}/{module}/{code.lower()}.md"
                if check["id"] in owners:
                    errors.append(f"{where}: unique IDs: {check['id']} is already defined in {owners[check['id']]}")
                owners.setdefault(check["id"], where)
    for slug in packs:
        manifest = read_json(reader, f"{PACKS_DIR}/{slug}/manifest.json", []) or {}
        if not isinstance(manifest, dict):
            continue
        audit = manifest.get("audit")
        if not isinstance(audit, dict):
            continue
        categories = audit.get("categories", [])
        if not isinstance(categories, list):
            continue
        for category in categories:
            if not isinstance(category, dict):
                continue
            reference = category.get("reference")
            if not isinstance(reference, str) or not reference:
                continue
            reference = f"{RULEBOOK}/{reference}"
            text = reader.read(reference)
            if text is None:
                continue
            for check in fragment_checks(parse_fragment(text, reference, [])):
                if check["id"] in owners:
                    errors.append(f"{reference}: unique IDs: {check['id']} is already defined in {owners[check['id']]}")


def verify(reader):
    errors = []
    modules = load_modules(reader, errors)
    packs = list_packs(reader)
    check_global_ids(reader, modules, packs, errors)
    if not packs:
        errors.append(f"{PACKS_DIR}: no pack found")
    codes_by_pack, totals = {}, {}
    for slug in packs:
        composed = compose_pack(reader, slug, modules, errors)
        codes_by_pack[slug] = {entry["category"] for entry in composed}
        checks = pack_checks(composed)
        totals[slug] = (len(checks), sum(check["core"] for check in checks))
    if codes_by_pack:
        common = set.intersection(*codes_by_pack.values())
        for module in UNIVERSAL_MODULES:
            for code in modules.get(module, {}):
                if code not in common:
                    errors.append(f"{MODULES_DIR}/{module}/{code.lower()}.md: module: code is not common to every pack")
    return list(dict.fromkeys(errors)), totals


def inventory(reader, slug):
    errors = []
    composed = compose_pack(reader, slug, load_modules(reader, errors), errors)
    categories = {entry["category"]: {"checks": 0, "core": 0} for entry in composed}
    checks = []
    for check in pack_checks(composed):
        categories[check["category"]]["checks"] += 1
        categories[check["category"]]["core"] += check["core"]
        checks.append({
            "id": check["id"],
            "category": check["category"],
            "source": check["origin"],
            **{key: check[key] for key in ("severity", "core", "evidence", "diff", "criterion")},
        })
    result = {
        "pack": slug,
        "checks": checks,
        "categories": categories,
        "totals": {"checks": len(checks), "core": sum(check["core"] for check in checks)},
    }
    return result, errors


def parse_core(value, label, errors):
    normalized = value.strip().lower()
    if normalized in ("✓", "true", "yes", "1"):
        return True
    if normalized in ("✗", "-", "false", "no", "0", ""):
        return False
    errors.append(f"{label}: invalid Core value `{value}`")
    return False


def load_map(text, errors):
    lines = [line for line in text.replace("\r\n", "\n").split("\n") if line.strip()]
    if not lines or tuple(lines[0].split("\t")) != MAP_HEADER:
        errors.append(f"map: header must be: {' <TAB> '.join(MAP_HEADER)}")
        return {}
    rows = {}
    for number, line in enumerate(lines[1:], 2):
        cells = line.split("\t")
        if len(cells) != len(MAP_HEADER):
            errors.append(f"map line {number}: expected {len(MAP_HEADER)} tab-separated cells, got {len(cells)}")
            continue
        row = dict(zip(MAP_HEADER, (cell.strip() for cell in cells)))
        key = (row["pack"], row["old_id"])
        if key in rows:
            errors.append(f"map line {number}: duplicate row for {key[0]} {key[1]}")
        rows[key] = row
    return rows


def check_successor(label, old, new, errors):
    if SEVERITIES.index(new["severity"]) < SEVERITIES.index(old["severity"]):
        errors.append(f"{label}: severity downgrade {old['severity']} → {new['severity']} ({new['id']})")
    if old["core"] and not new["core"]:
        errors.append(f"{label}: Core downgrade ({new['id']})")


def compare_pack(slug, old_checks, new_checks, rows, errors):
    """Return the check IDs gained by a pack, appending every mapping violation to errors."""
    old_by_id = {check["id"]: check for check in old_checks}
    new_by_id = {check["id"]: check for check in new_checks}
    successors = set()
    for (pack, old_id) in rows:
        if pack == slug and old_id not in old_by_id:
            errors.append(f"{slug}: {old_id}: map row for a check absent from the baseline")
    for old_id, old in old_by_id.items():
        label = f"{slug}: {old_id}"
        row = rows.get((slug, old_id))
        if row is None:
            new = new_by_id.get(old_id)
            if new is None:
                errors.append(f"{label}: unaccounted: no map row and ID no longer present")
                continue
            successors.add(old_id)
            if new["origin"] != old["origin"]:
                errors.append(f"{label}: location changed to {new['origin']} without a map row")
            check_successor(label, old, new, errors)
            continue
        if row["outcome"] not in OUTCOMES:
            errors.append(f"{label}: unknown outcome `{row['outcome']}`")
        new_ids = [item.strip() for item in row["new_ids"].split(",") if item.strip()]
        if not new_ids:
            errors.append(f"{label}: map row has no new_ids")
            continue
        severities = [item.strip() for item in row["new_severity"].split(",")]
        cores = [item.strip() for item in row["new_core"].split(",")]
        if len(severities) not in (1, len(new_ids)) or len(cores) not in (1, len(new_ids)):
            errors.append(f"{label}: new_severity/new_core need one value or one per new ID")
            continue
        if row["old_severity"] != old["severity"] or parse_core(row["old_core"], label, errors) != old["core"]:
            errors.append(f"{label}: old_severity/old_core do not match the baseline")
        locations = set()
        for index, new_id in enumerate(new_ids):
            new = new_by_id.get(new_id)
            if new is None:
                errors.append(f"{label}: successor {new_id} does not exist in the composed pack")
                continue
            successors.add(new_id)
            locations.add(new["origin"])
            check_successor(label, old, new, errors)
            severity = severities[index if len(severities) > 1 else 0]
            core = parse_core(cores[index if len(cores) > 1 else 0], label, errors)
            if severity != new["severity"] or core != new["core"]:
                errors.append(f"{label}: new_severity/new_core do not match successor {new_id}")
        listed = {item.strip() for item in row["location"].split(",")}
        if locations and listed != locations:
            errors.append(f"{label}: location `{row['location']}` does not match {', '.join(sorted(locations))}")
    return [check_id for check_id in new_by_id if check_id not in old_by_id and check_id not in successors]


def compare(baseline, current, map_text):
    errors, gained = [], {}
    rows = load_map(map_text, errors)
    old_modules = load_modules(baseline, [])
    new_modules = load_modules(current, errors)
    old_packs, new_packs = list_packs(baseline), list_packs(current)
    if not old_packs:
        errors.append("baseline: no pack found")
    for pack in sorted({pack for pack, _ in rows} - set(old_packs)):
        errors.append(f"map: unknown baseline pack `{pack}`")
    for slug in sorted(set(old_packs) | set(new_packs)):
        old = pack_checks(compose_pack(baseline, slug, old_modules, errors, strict=False)) if slug in old_packs else []
        new = pack_checks(compose_pack(current, slug, new_modules, errors)) if slug in new_packs else []
        gained[slug] = compare_pack(slug, old, new, rows, errors)
    return list(dict.fromkeys(errors)), gained


def report_errors(errors):
    for error in errors:
        print(error, file=sys.stderr)
    print(f"FAIL: {len(errors)} error(s)", file=sys.stderr)
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compose and verify Goat Audit packs.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="repository root")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("verify", help="verify all packs and modules")
    compose_parser = commands.add_parser("compose", help="write the composed category references of one pack")
    compose_parser.add_argument("--pack", required=True)
    compose_parser.add_argument("--out", required=True)
    inventory_parser = commands.add_parser("inventory", help="print the composed check inventory of one pack as JSON")
    inventory_parser.add_argument("--pack", required=True)
    compare_parser = commands.add_parser("compare", help="check the migration map against a git baseline")
    compare_parser.add_argument("--baseline", required=True)
    compare_parser.add_argument("--map", required=True)
    args = parser.parse_args(argv)
    reader = FsReader(args.root)

    if args.command == "verify":
        errors, totals = verify(reader)
        for slug, (checks, core) in totals.items():
            ratio = 100 * core / checks if checks else 0
            print(f"{slug}: {checks} checks, {core} Core ({ratio:.2f}%)")
        if errors:
            return report_errors(errors)
        print("OK")
        return 0

    if args.command == "compare":
        try:
            baseline = GitReader(args.root, args.baseline)
            map_text = Path(args.map).read_text(encoding="utf-8")
        except (OSError, ValueError) as error:
            return report_errors([str(error)])
        errors, gained = compare(baseline, reader, map_text)
        for slug, ids in gained.items():
            print(f"{slug}: {len(ids)} check(s) gained")
            for check_id in ids:
                print(f"  {check_id}")
        if errors:
            return report_errors(errors)
        print("OK")
        return 0

    if args.pack not in list_packs(reader):
        return report_errors([f"unknown pack: {args.pack}"])
    if args.command == "inventory":
        result, errors = inventory(reader, args.pack)
        if errors:
            return report_errors(errors)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    errors = []
    composed = compose_pack(reader, args.pack, load_modules(reader, errors), errors)
    if errors:
        return report_errors(errors)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for entry in composed:
        (out / entry["basename"]).write_text(render(entry["data"]), encoding="utf-8")
    print(f"{args.pack}: {len(composed)} reference file(s) written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
