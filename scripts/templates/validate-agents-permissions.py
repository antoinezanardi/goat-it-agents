#!/usr/bin/env python3
"""Validate the canonical templates (`templates/agents/*.md` and `templates/opencode.json`) for OpenCode V2 shell permission presets, allowed/never-allowed fixtures and deny patterns.

Stdlib only. Parses the YAML-like `permissions:` list from each agent frontmatter, evaluates
shell rules with OpenCode V2 resource matching by full-string wildcard matching on whole command
strings (last matching rule wins, default `ask`; backslash-to-slash normalization is emulated on
both pattern and value like OpenCode's `wildcard.match`; compound-command splitting and
quoted-operator parsing are not emulated), and checks the canonical read-only preset on every
shell-capable agent, allowed/never-allowed/asked/denied command fixtures, git-operator gh api
fixtures, orchestrator allowed/denied fixtures and forbidden overbroad deny globs.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
AGENTS_DIR = ROOT / "templates" / "agents"
OPENCODE_CONFIG = ROOT / "templates" / "opencode.json"
FIXTURES = ROOT / "scripts" / "templates" / "agents-permissions-fixture.json"
NON_SHELL_AGENTS = {"docs-fetcher"}
IMPLEMENTER_AGENT = "implementer"

CANONICAL_READONLY_ALLOWS = [
    "git status *",
    "git log *",
    "git diff *",
    "git show *",
    "git rev-parse *",
    "git merge-base *",
    "git blame *",
    "git ls-files *",
    "git grep *",
    "git tag --list *",
    "git branch",
    "git branch --show-current",
    "git branch --list *",
    "git branch -a",
    "git branch -r",
    "git branch -v",
    "git branch -vv",
    "ls *",
    "cat *",
    "head *",
    "tail *",
    "wc *",
    "grep *",
    "rg *",
    "find *",
    "sed -n *",
    "od *",
    "fd *",
    "tree *",
    "stat *",
    "readlink *",
    "pwd",
    "which *",
    "cut *",
    "sort *",
    "uniq *",
    "jq *",
    "awk *",
    "cd *",
    "echo *",
    "printf *",
    "command -v *",
    "diff *",
    "comm *",
    "git check-ignore *",
    "git for-each-ref *",
    "git remote -v",
    "git worktree list",
    "git ls-remote origin",
]

_DECODER = json.JSONDecoder()


@dataclass(frozen=True)
class Rule:
    action: str
    resource: str
    effect: str
    line: int


def parse_scalar(raw: str) -> str:
    if raw.startswith('"'):
        value, _ = _DECODER.raw_decode(raw)
        if not isinstance(value, str):
            raise ValueError(f"expected a string scalar, got {value!r}")
        return value
    if raw.startswith("'"):
        closing = raw.find("'", 1)
        if closing != -1:
            return raw[1:closing]
        return raw[1:]
    return raw.split(" #", 1)[0].strip()


def build_rule(path: Path, line: int, fields: dict[str, str]) -> Rule:
    missing = [key for key in ("action", "resource", "effect") if key not in fields]
    if missing:
        raise ValueError(f"{path}:{line}: permission rule missing {', '.join(missing)}")
    return Rule(fields["action"], fields["resource"], fields["effect"], line)


def parse_frontmatter_rules(path: Path) -> list[Rule]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing YAML frontmatter")
    rules: list[Rule] = []
    in_permissions = False
    current: dict[str, str] | None = None
    current_line = 0
    for line_number, raw in enumerate(lines[1:], start=2):
        if raw.strip() == "---":
            break
        stripped = raw.strip()
        if not in_permissions:
            if stripped == "permissions:":
                in_permissions = True
            continue
        if stripped and not raw[0].isspace() and not stripped.startswith("#"):
            break
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            if current is not None:
                rules.append(build_rule(path, current_line, current))
            current = {}
            current_line = line_number
            stripped = stripped[2:].strip()
        if current is None:
            raise ValueError(f"{path}:{line_number}: permission field outside a rule")
        if ":" not in stripped:
            raise ValueError(f"{path}:{line_number}: invalid permission line {raw!r}")
        key, value = stripped.split(":", 1)
        current[key.strip()] = parse_scalar(value.strip())
    if current is not None:
        rules.append(build_rule(path, current_line, current))
    if not in_permissions:
        raise ValueError(f"{path}: permissions section not found")
    return rules


def normalize_wildcard_text(text: str) -> str:
    """Emulate OpenCode wildcard normalization: every backslash becomes a forward slash."""
    return text.replace("\\", "/")


@lru_cache(maxsize=None)
def compile_pattern(pattern: str) -> re.Pattern[str]:
    normalized = normalize_wildcard_text(pattern)
    parts: list[str] = []
    for character in normalized:
        if character == "*":
            parts.append(".*")
        elif character == "?":
            parts.append(".")
        else:
            parts.append(re.escape(character))
    return re.compile("".join(parts), re.DOTALL)


def resource_matches(pattern: str, value: str) -> bool:
    normalized_pattern = normalize_wildcard_text(pattern)
    normalized_value = normalize_wildcard_text(value)
    if compile_pattern(normalized_pattern).fullmatch(normalized_value):
        return True
    if normalized_pattern.endswith(" *"):
        return compile_pattern(normalized_pattern[:-2]).fullmatch(normalized_value) is not None
    return False


def effective_shell_effect(rules: list[Rule], command: str) -> str:
    effect = "ask"
    for rule in rules:
        if rule.action == "shell" and resource_matches(rule.resource, command):
            effect = rule.effect
    return effect


def fixture_list(fixtures: dict[str, object], name: str) -> list[str]:
    value = fixtures.get(name)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(f"fixtures: {name!r} must be a list of strings")
    return value


def validate() -> tuple[list[str], int, int]:
    errors: list[str] = []
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    if not isinstance(fixtures, dict):
        raise ValueError("fixtures: top-level value must be an object")
    allowed_subcommands = fixture_list(fixtures, "allowedSubcommands")
    never_allowed_subcommands = fixture_list(fixtures, "neverAllowedSubcommands")
    denied_subcommands = fixture_list(fixtures, "deniedSubcommands")
    asked_subcommands = fixture_list(fixtures, "askedSubcommands")
    orchestrator_denied = fixture_list(fixtures, "orchestratorDenied")
    orchestrator_allowed = fixture_list(fixtures, "orchestratorAllowed")
    git_operator_allowed = fixture_list(fixtures, "gitOperatorAllowed")
    git_operator_denied = fixture_list(fixtures, "gitOperatorDenied")
    git_operator_ask = fixture_list(fixtures, "gitOperatorAsk")
    overbroad_patterns = set(fixture_list(fixtures, "overbroadDenyPatterns"))
    implementer_exemptions = set(fixture_list(fixtures, "implementerExemptions"))
    implementer_allowed = fixture_list(fixtures, "implementerAllowed")
    implementer_asked = fixture_list(fixtures, "implementerAsked")
    for command in sorted(implementer_exemptions):
        if command not in implementer_allowed and command not in implementer_asked:
            errors.append(
                f"fixtures: implementerExemptions entry {command!r} is not covered by implementerAllowed or implementerAsked"
            )

    agent_paths = sorted(AGENTS_DIR.glob("*.md"))
    if not agent_paths:
        raise ValueError(f"no agent definitions found in {AGENTS_DIR}")
    all_agents: dict[str, list[Rule]] = {
        path.stem: parse_frontmatter_rules(path) for path in agent_paths
    }
    shell_agents = {
        name: rules
        for name, rules in all_agents.items()
        if name not in NON_SHELL_AGENTS
    }

    for agent_name, rules in shell_agents.items():
        allowed_resources = {
            rule.resource
            for rule in rules
            if rule.action == "shell" and rule.effect == "allow"
        }
        for resource in CANONICAL_READONLY_ALLOWS:
            if resource not in allowed_resources:
                errors.append(f"{agent_name}: missing canonical shell allow rule {resource!r}")

        has_ask_catch_all = any(
            rule.action == "shell" and rule.resource == "*" and rule.effect == "ask"
            for rule in rules
        )
        if not has_ask_catch_all:
            errors.append(
                f"{agent_name}: missing shell `*` ask catch-all rule (OpenCode base policy allows unlisted shell commands without it)"
            )
        elif effective_shell_effect(rules, "__goat_it_unlisted_command__") != "ask":
            errors.append(
                f"{agent_name}: unlisted shell command does not resolve to 'ask'; check shell `*` ask catch-all ordering"
            )

        for command in allowed_subcommands:
            effect = effective_shell_effect(rules, command)
            if effect != "allow":
                errors.append(
                    f"{agent_name}: allowed subcommand resolved to {effect!r} instead of 'allow': {command!r}"
                )
        for command in never_allowed_subcommands:
            if agent_name == IMPLEMENTER_AGENT and command in implementer_exemptions:
                continue
            effect = effective_shell_effect(rules, command)
            if effect == "allow":
                errors.append(f"{agent_name}: forbidden subcommand resolved to 'allow': {command!r}")
        for command in denied_subcommands:
            if agent_name == IMPLEMENTER_AGENT and command in implementer_exemptions:
                continue
            effect = effective_shell_effect(rules, command)
            if effect != "deny":
                errors.append(
                    f"{agent_name}: denied subcommand resolved to {effect!r} instead of 'deny': {command!r}"
                )
        for command in asked_subcommands:
            effect = effective_shell_effect(rules, command)
            if effect != "ask":
                errors.append(
                    f"{agent_name}: asked subcommand resolved to {effect!r} instead of 'ask': {command!r}"
                )

    implementer_rules = shell_agents.get(IMPLEMENTER_AGENT)
    if implementer_rules is None:
        errors.append("implementer: agent definition not found")
    else:
        for command in implementer_allowed:
            effect = effective_shell_effect(implementer_rules, command)
            if effect != "allow":
                errors.append(
                    f"implementer: allowed file command resolved to {effect!r} instead of 'allow': {command!r}"
                )
        for command in implementer_asked:
            effect = effective_shell_effect(implementer_rules, command)
            if effect != "ask":
                errors.append(
                    f"implementer: asked file command resolved to {effect!r} instead of 'ask': {command!r}"
                )

    for agent_name, rules in all_agents.items():
        for rule in rules:
            if (
                rule.action == "shell"
                and rule.effect == "deny"
                and rule.resource in overbroad_patterns
            ):
                errors.append(
                    f"{agent_name}:{rule.line}: overbroad shell deny pattern {rule.resource!r}"
                )

    git_operator_rules = shell_agents.get("git-operator")
    if git_operator_rules is None:
        errors.append("git-operator: agent definition not found")
    else:
        for command in git_operator_allowed:
            effect = effective_shell_effect(git_operator_rules, command)
            if effect != "allow":
                errors.append(
                    f"git-operator: allowed gh api read resolved to {effect!r} instead of 'allow': {command!r}"
                )
        for command in git_operator_denied:
            effect = effective_shell_effect(git_operator_rules, command)
            if effect != "deny":
                errors.append(
                    f"git-operator: denied gh api mutation resolved to {effect!r} instead of 'deny': {command!r}"
                )
        for command in git_operator_ask:
            effect = effective_shell_effect(git_operator_rules, command)
            if effect != "ask":
                errors.append(
                    f"git-operator: documented gh api mutation resolved to {effect!r} instead of 'ask': {command!r}"
                )

    orchestrator_rules = shell_agents.get("orchestrator")
    if orchestrator_rules is None:
        errors.append("orchestrator: agent definition not found")
    else:
        for command in orchestrator_allowed:
            effect = effective_shell_effect(orchestrator_rules, command)
            if effect != "allow":
                errors.append(
                    f"orchestrator: allowed subcommand resolved to {effect!r} instead of 'allow': {command!r}"
                )
        for command in orchestrator_denied:
            effect = effective_shell_effect(orchestrator_rules, command)
            if effect != "deny":
                errors.append(
                    f"orchestrator: denied subcommand resolved to {effect!r} instead of 'deny': {command!r}"
                )

    config = json.loads(OPENCODE_CONFIG.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("templates/opencode.json: top-level value must be an object")
    policies = config.get("policies", [])
    if not isinstance(policies, list):
        raise ValueError("templates/opencode.json: 'policies' must be a list")
    for index, policy in enumerate(policies):
        if not isinstance(policy, dict):
            continue
        resource = policy.get("resource")
        if not isinstance(resource, str):
            continue
        candidates = {resource}
        if resource.startswith("shell:"):
            candidates.add(resource[len("shell:") :])
        matched = sorted(candidates & overbroad_patterns)
        if matched:
            errors.append(
                f"templates/opencode.json: policies[{index}] resource {resource!r} uses forbidden overbroad deny pattern {matched[0]!r}"
            )

    total_rules = sum(len(rules) for rules in shell_agents.values())
    return errors, len(shell_agents), total_rules


def main() -> int:
    try:
        errors, agent_count, rule_count = validate()
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Permissions validation failed: {error}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Permissions validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"Permissions validation OK: {agent_count} agents, {rule_count} rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
