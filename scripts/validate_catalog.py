#!/usr/bin/env python3
"""Deterministic public-catalog, CLI-listing, and install checks."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


EXPECTED = {
    "baton", "ci-and-perf-audit", "codebase-slop-audit", "deepen-prompt",
    "deslop", "eli5", "eval-instructions", "expert-review", "explain-system",
    "film-director",
    "find-the-story", "first-viewing", "friction", "friction-triage",
    "less-but-better", "pr-preflight", "pr-review-feedback", "skill-forge",
    "skill-grinder", "test-suite-prune", "ui-crit", "vet-idea",
}
USER_INVOKED = {
    "baton", "eli5", "expert-review", "skill-forge", "skill-grinder", "vet-idea",
}
GROUPS = {
    "Audits": ["codebase-slop-audit", "test-suite-prune", "ci-and-perf-audit", "ui-crit"],
    "Software delivery": ["pr-preflight", "pr-review-feedback"],
    "Thinking and review": ["vet-idea", "deepen-prompt", "expert-review", "explain-system"],
    "Agent operations": ["baton", "friction", "friction-triage", "eval-instructions", "skill-grinder", "skill-forge"],
    "Writing": ["deslop", "eli5"],
    "Film and story": ["film-director", "find-the-story", "first-viewing", "less-but-better"],
}
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json", ".py", ".txt"}
# Generic leak patterns only: this file must not name any skill, tool, or
# employer that is not part of the public catalog.
FORBIDDEN_PATTERNS = {
    r"~/(?:handoffs|notes|journal)\b": "personal home-directory path",
    r"\b[A-Za-z0-9._%+-]+@(?!example\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b": "email address",
}
# References to skills by name are only allowed for skills in this catalog.
SKILL_REFERENCE = re.compile(
    r"`([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`\s+skill\b"
    r"|\bSkill\(([a-z][a-z0-9]*(?:-[a-z0-9]+)*)\)"
    r"|\binvoke the `([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`"
)
FORBIDDEN_NAMES = {".DS_Store", "__pycache__"}
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
BUNDLED_PATH = re.compile(r"(?<![\w/])((?:scripts|references|assets)/[A-Za-z0-9_./-]+)")


class ValidationError(Exception):
    pass


def fail(message: str) -> None:
    raise ValidationError(message)


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(f"{path}: missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        fail(f"{path}: unclosed YAML frontmatter")
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        match = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if match:
            key = match.group(1)
            if key in fields:
                fail(f"{path}: duplicate frontmatter key: {key}")
            fields[key] = match.group(2).strip()
            continue
        if line.startswith((" ", "\t")) or not line.strip() or line.startswith("#"):
            continue
        equivalent_key = re.match(
            r"^(?:[a-zA-Z0-9_-]+|\"[^\"]+\"|'[^']+')\s*:",
            line,
        )
        explicit_key = re.match(r"^\?\s+", line)
        if equivalent_key or explicit_key:
            fail(f"{path}: frontmatter keys must use canonical unquoted 'key:' syntax")
        fail(f"{path}: unsupported frontmatter syntax: {line}")
    return fields


def parse_openai_implicit_invocation(path: Path) -> bool | None:
    lines = path.read_text(encoding="utf-8").splitlines()
    policy_lines: list[int] = []
    for index, line in enumerate(lines):
        if line.startswith((" ", "\t")):
            continue
        match = re.match(r"^(?:policy|\"policy\"|'policy')\s*:", line)
        if match:
            if line != "policy:":
                fail(f"{path}: policy key must use the canonical 'policy:' form")
            policy_lines.append(index)
        elif re.match(r"^\?\s+(?:policy|\"policy\"|'policy')\b", line):
            fail(f"{path}: policy key must use the canonical 'policy:' form")
    if not policy_lines:
        return None
    if len(policy_lines) != 1:
        fail(f"{path}: expected at most one policy block")

    values: list[bool] = []
    for line in lines[policy_lines[0] + 1:]:
        if line and not line[0].isspace():
            break
        match = re.fullmatch(r"  allow_implicit_invocation: (true|false)", line)
        if match:
            values.append(match.group(1) == "true")
            continue
        equivalent_key = re.match(
            r"^\s+(?:allow_implicit_invocation|\"allow_implicit_invocation\"|"
            r"'allow_implicit_invocation')\s*:",
            line,
        )
        explicit_key = re.match(
            r"^\s+\?\s+(?:allow_implicit_invocation|\"allow_implicit_invocation\"|"
            r"'allow_implicit_invocation')\b",
            line,
        )
        if equivalent_key or explicit_key:
            fail(
                f"{path}: allow_implicit_invocation must use the canonical "
                "'  allow_implicit_invocation: true|false' form"
            )
    if len(values) != 1:
        fail(f"{path}: policy must define allow_implicit_invocation exactly once")
    return values[0]


def validate_openai_invocation(name: str, path: Path) -> None:
    allow_implicit = parse_openai_implicit_invocation(path)
    if name in USER_INVOKED and allow_implicit is not False:
        fail(f"{path}: user-invoked skill must disable implicit invocation")
    if name not in USER_INVOKED and allow_implicit is False:
        fail(f"{path}: model-invoked skill must not disable implicit invocation")


def validate_static(root: Path) -> None:
    skill_dirs = {path.parent.name: path.parent for path in (root / "skills").glob("*/SKILL.md")}
    if set(skill_dirs) != EXPECTED:
        fail(f"expected skills {sorted(EXPECTED)}, found {sorted(skill_dirs)}")
    config = json.loads((root / "skills.sh.json").read_text(encoding="utf-8"))
    if config.get("$schema") != "https://skills.sh/schemas/skills.sh.schema.json":
        fail("skills.sh.json has the wrong schema")
    actual_groups = {group.get("title"): group.get("skills") for group in config.get("groupings", [])}
    if actual_groups != GROUPS:
        fail(f"skills.sh.json groups differ from the catalog contract: {actual_groups}")
    grouped = [skill for skills in actual_groups.values() for skill in skills]
    if len(grouped) != len(set(grouped)) or set(grouped) != EXPECTED:
        fail("skills.sh.json must group each expected skill exactly once")

    claude_marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    claude_plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    cursor_plugin = json.loads((root / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if not claude_marketplace.get("plugins") or claude_marketplace["plugins"][0].get("source") != "./":
        fail(".claude-plugin/marketplace.json must point at './'")
    if claude_plugin.get("name") != claude_marketplace["plugins"][0].get("name"):
        fail(".claude-plugin/plugin.json name must match marketplace entry")
    if cursor_plugin.get("skills") != "./skills/":
        fail(".cursor-plugin/plugin.json must point skills at './skills/'")

    for name, directory in sorted(skill_dirs.items()):
        fields = parse_frontmatter(directory / "SKILL.md")
        if fields.get("name") != name:
            fail(f"{directory}: frontmatter name must match directory")
        if not fields.get("description"):
            fail(f"{directory}: missing frontmatter description")
        disabled = fields.get("disable-model-invocation")
        if name in USER_INVOKED and disabled != "true":
            fail(f"{directory}: user-invoked skill must set disable-model-invocation: true")
        if name not in USER_INVOKED and disabled is not None:
            fail(f"{directory}: model-invoked skill must omit disable-model-invocation")
        metadata = directory / "agents" / "openai.yaml"
        if metadata.exists():
            metadata_text = metadata.read_text(encoding="utf-8")
            if not metadata_text.startswith("interface:\n"):
                fail(f"{metadata}: must use the interface mapping")
            for key in ("display_name:", "short_description:", "default_prompt:"):
                if key not in metadata_text:
                    fail(f"{metadata}: missing {key}")
            validate_openai_invocation(name, metadata)
        elif name in USER_INVOKED:
            fail(f"{directory}: user-invoked skill must include agents/openai.yaml")

    for path in root.rglob("*"):
        if ".git" in path.parts:
            continue
        lower_name = path.name.lower()
        if (
            path.name in FORBIDDEN_NAMES
            or path.suffix == ".pyc"
            or lower_name.endswith((".bak", ".orig", "~"))
            or ".pre-" in lower_name
            or "backup" in lower_name
        ):
            fail(f"forbidden generated or backup file: {path.relative_to(root)}")
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r"/(?:Users|home)/[^/\s]+", text) or re.search(r"[A-Za-z]:\\Users\\", text):
            fail(f"{path.relative_to(root)} contains a machine-specific home path")
        if ("/" + "Projects" + "/") in text:
            fail(f"{path.relative_to(root)} contains a local project path")
        for pattern, label in FORBIDDEN_PATTERNS.items():
            if re.search(pattern, text):
                fail(f"{path.relative_to(root)} contains {label}")
        if path.name != "validate_catalog.py":
            for match in SKILL_REFERENCE.finditer(text):
                referenced = next(group for group in match.groups() if group)
                if referenced not in EXPECTED:
                    fail(
                        f"{path.relative_to(root)} references a skill "
                        f"not in the public catalog: {referenced}"
                    )

    for skill_dir in skill_dirs.values():
        for source in skill_dir.rglob("*.md"):
            text = source.read_text(encoding="utf-8")
            for target in MARKDOWN_LINK.findall(text):
                clean = target.split("#", 1)[0].strip()
                if not clean or clean.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                resolved = (source.parent / clean).resolve()
                try:
                    resolved.relative_to(skill_dir.resolve())
                except ValueError:
                    fail(f"{source.relative_to(root)} has an escaping internal link: {target}")
                if not resolved.exists():
                    fail(f"{source.relative_to(root)} has broken internal link: {target}")
            if source.name == "SKILL.md":
                for target in BUNDLED_PATH.findall(text):
                    clean = target.rstrip(".,:;)")
                    if not (skill_dir / clean).exists():
                        fail(f"{source.relative_to(root)} references missing bundled path: {clean}")


def validate_list_output(path: Path) -> None:
    text = ANSI.sub("", path.read_text(encoding="utf-8"))
    match = re.search(r"Found\s+(\d+)\s+skills", text)
    if not match or int(match.group(1)) != len(EXPECTED):
        fail(f"skills CLI did not report exactly {len(EXPECTED)} skills")
    listed = set(re.findall(r"^│\s{4}([a-z0-9-]+)\s*$", text, re.MULTILINE))
    if listed != EXPECTED:
        fail(f"skills CLI listed {sorted(listed)}, expected {sorted(EXPECTED)}")


def directory_snapshot(directory: Path) -> dict[str, str]:
    return {
        str(path.relative_to(directory)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in directory.rglob("*")
        if path.is_file() and path.name not in FORBIDDEN_NAMES and path.suffix != ".pyc"
    }


def validate_install(home: Path, root: Path, *, local_source: bool = False) -> None:
    canonical_root = home / ".agents" / "skills"
    canonical = {path.name for path in canonical_root.iterdir() if path.is_dir()}
    if canonical != EXPECTED:
        fail(f"canonical install has {sorted(canonical)}, expected {sorted(EXPECTED)}")
    claude_root = home / ".claude" / "skills"
    for skill in EXPECTED:
        link = claude_root / skill
        if not link.is_symlink():
            fail(f"Claude install is not a symlink: {link}")
        if link.resolve() != (canonical_root / skill).resolve():
            fail(f"Claude symlink does not target canonical copy: {link}")
        if local_source and directory_snapshot(canonical_root / skill) != directory_snapshot(root / "skills" / skill):
            fail(f"local install differs from checked-out source: {skill}")
    lock_path = home / ".agents" / ".skill-lock.json"
    if local_source and not lock_path.exists():
        return
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"invalid global skill lock: {exc}")
    if set(lock.get("skills", {})) != EXPECTED:
        fail("global skill lock does not contain exactly the installed catalog")
    for skill, entry in lock["skills"].items():
        if not entry.get("source") or not entry.get("skillFolderHash"):
            fail(f"lock entry for {skill} cannot support update checks")


def validate_known_validator_warning(path: Path) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not str(payload.get("skill_dir", "")).endswith("/skills/skill-grinder"):
        fail("validator warning exception is only valid for skill-grinder")
    warnings = [result for result in payload.get("results", []) if result.get("level") == "warning"]
    if payload.get("errors") != 0 or len(warnings) != 1:
        fail("skill-grinder must have zero validator errors and exactly one known warning")
    warning = warnings[0]
    if (
        warning.get("category") != "Tokens"
        or warning.get("file") != "SKILL.md"
        or "spec recommends < 5000" not in warning.get("message", "")
    ):
        fail(f"unexpected skill-grinder validator warning: {warning}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--list-output", type=Path)
    parser.add_argument("--home", type=Path)
    parser.add_argument("--local-source", action="store_true")
    parser.add_argument("--validator-json", type=Path)
    args = parser.parse_args()
    try:
        validate_static(args.root.resolve())
        if args.list_output:
            validate_list_output(args.list_output)
        if args.home:
            validate_install(args.home.resolve(), args.root.resolve(), local_source=args.local_source)
        if args.validator_json:
            validate_known_validator_warning(args.validator_json)
    except (ValidationError, OSError, json.JSONDecodeError) as exc:
        print(f"catalog validation failed: {exc}", file=sys.stderr)
        return 1
    print("catalog validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
