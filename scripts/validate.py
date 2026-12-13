#!/usr/bin/env python3
"""Stdlib-only repository validation for AWP.

The secret check recognizes only Anthropic-key shapes; it is a tripwire, not a scanner.
Checks: skill frontmatter against the Agent Skills spec subset AWP uses,
relative Markdown links, fixture split integrity, and obvious secret shapes.
Exit 0 only when every check passes.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SECRET_RE = re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}|ANTHROPIC_API_KEY\s*=\s*\S+")
SKIP_DIRS = {".git", "node_modules"}


def _files(root: Path, suffix: str) -> list[Path]:
    return [p for p in root.rglob(f"*{suffix}") if not SKIP_DIRS & set(p.relative_to(root).parts)]


def parse_frontmatter(text: str) -> dict[str, str] | None:
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"')
            if fields[key.strip()] in {">", "|", ">-", "|-"}:
                fields[key.strip()] = ""  # block scalars are outside the spec subset AWP uses
    return fields


def check_skills(root: Path) -> list[str]:
    errors: list[str] = []
    for skill in sorted([*root.glob("skills/*/SKILL.md"), *root.glob("evals/candidates/*/CANDIDATE.md"), *root.glob("evals/activation/variants/*/*/CANDIDATE.md")]):
        text = skill.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        rel = skill.relative_to(root)
        if fm is None:
            errors.append(f"{rel}: missing frontmatter")
            continue
        name, desc = fm.get("name", ""), fm.get("description", "")
        if not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{rel}: invalid name {name!r}")
        if name != skill.parent.name:
            errors.append(f"{rel}: name {name!r} must match directory {skill.parent.name!r}")
        if not desc or len(desc) > 1024:
            errors.append(f"{rel}: description missing or over 1024 chars")
        if len(text.splitlines()) > 500:
            errors.append(f"{rel}: body over 500 lines")
    return errors


def check_discoverable(root: Path) -> list[str]:
    """Installers scan the whole repository for SKILL.md, so only skills/ may contain one.

    Evaluated or retired candidates are stored as CANDIDATE.md so that a command such as
    `npx skills add <this repo>` never offers them as supported skills.
    """
    errors: list[str] = []
    for p in root.rglob("SKILL.md"):
        parts = p.relative_to(root).parts
        if SKIP_DIRS & set(parts):
            continue
        if parts[0] != "skills" or len(parts) != 3:
            errors.append(f"{p.relative_to(root)}: SKILL.md outside skills/<name>/ would be discovered by installers")
    return errors


FENCE_RE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def check_links(root: Path) -> list[str]:
    errors: list[str] = []
    for md in _files(root, ".md"):
        text = FENCE_RE.sub("", md.read_text(encoding="utf-8"))
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = target.split("#", 1)[0].split("?", 1)[0]
            if path.startswith("/"):
                errors.append(f"{md.relative_to(root)}: absolute link {target}")
            elif path and not (md.parent / path).resolve().exists():
                errors.append(f"{md.relative_to(root)}: broken link {target}")
    return errors


def check_fixtures(root: Path) -> list[str]:
    errors: list[str] = []
    ids: dict[str, str] = {}
    for fx in sorted(root.glob("evals/scenarios/*/*.json")):
        split = fx.parent.name
        rel = fx.relative_to(root)
        try:
            data = json.loads(fx.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        if split not in {"dev", "holdout"}:
            errors.append(f"{rel}: split directory must be dev or holdout")
        if not isinstance(data, dict):
            errors.append(f"{rel}: fixture must be a JSON object")
            continue
        sid = data.get("id")
        if not sid:
            errors.append(f"{rel}: missing id")
        elif sid in ids:
            errors.append(f"{rel}: duplicate id {sid} (also {ids[sid]})")
        else:
            ids[sid] = str(rel)
    return errors


def check_secrets(root: Path) -> list[str]:
    errors: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or SKIP_DIRS & set(path.relative_to(root).parts):
            continue
        if path.suffix in {".png", ".jpg", ".zip"} or path.relative_to(root).as_posix() == "scripts/validate.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if SECRET_RE.search(text):
            errors.append(f"{path.relative_to(root)}: secret-shaped content")
    return errors


def main(root: Path = ROOT) -> int:
    errors = check_skills(root) + check_discoverable(root) + check_links(root) + check_fixtures(root) + check_secrets(root)
    for err in errors:
        print(f"FAIL {err}")
    print("validate: PASS" if not errors else f"validate: FAIL ({len(errors)})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
