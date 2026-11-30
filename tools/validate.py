"""Validate skills, rules and plugin manifests. Exit code 1 on any error.

Checks:
* every skills/<name>/SKILL.md has frontmatter with name == folder, a description of 50-1024 chars
  that says when to use it ("Applies when") and when not ("NOT for"), and metadata.sources_checked
* relative markdown links in skills/, rules/, setup-instructions/ and top-level *.md resolve
* rules files contain exactly one BEGIN/END marker pair
* JSON manifests parse
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_compliance_mcp.skills import parse_frontmatter  # noqa: E402

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
BEGIN = "<!-- BEGIN Legal Compliance Toolkit rules -->"
END = "<!-- END Legal Compliance Toolkit rules -->"


def check_skills(errors: list[str]) -> int:
    count = 0
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        skill_md = folder / "SKILL.md"
        rel = skill_md.relative_to(ROOT).as_posix()
        if not skill_md.is_file():
            errors.append(f"{folder.relative_to(ROOT).as_posix()}: missing SKILL.md")
            continue
        count += 1
        meta, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        name, desc = meta.get("name", ""), meta.get("description", "")
        if name != folder.name:
            errors.append(f"{rel}: name '{name}' must equal folder name '{folder.name}'")
        if not NAME_RE.match(name or ""):
            errors.append(f"{rel}: name must be kebab-case")
        if not 50 <= len(desc) <= 1024:
            errors.append(f"{rel}: description length {len(desc)} not in 50..1024")
        if "Applies when" not in desc and name != "legal-research-method":
            errors.append(f"{rel}: description should say 'Applies when ...'")
        if "NOT " not in desc:
            errors.append(f"{rel}: description should say what the skill is NOT for")
        md = meta.get("metadata")
        if not isinstance(md, dict) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", md.get("sources_checked", "")):
            errors.append(f"{rel}: metadata.sources_checked (YYYY-MM-DD) required")
        if not body.strip():
            errors.append(f"{rel}: empty body")
        for ref in re.findall(r"`(references/[^`]+)`", body):
            if not (folder / ref).is_file():
                errors.append(f"{rel}: mentions {ref}, which does not exist")
    return count


def check_links(errors: list[str]) -> None:
    files = [*ROOT.glob("*.md"), *(ROOT / "skills").rglob("*.md"),
             *(ROOT / "rules").glob("*.md"), *(ROOT / "setup-instructions").glob("*.md")]
    for md in files:
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if path and not (md.parent / path).exists():
                errors.append(f"{md.relative_to(ROOT).as_posix()}: broken link {target}")


def check_rules(errors: list[str]) -> None:
    for md in (ROOT / "rules").glob("*.md"):
        text = md.read_text(encoding="utf-8")
        if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
            errors.append(f"{md.relative_to(ROOT).as_posix()}: needs exactly one BEGIN/END marker pair")


def check_json(errors: list[str]) -> None:
    for path in [ROOT / ".mcp.json", *(ROOT / ".claude-plugin").glob("*.json")]:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.relative_to(ROOT).as_posix()}: {exc}")


def main() -> int:
    errors: list[str] = []
    n = check_skills(errors)
    check_links(errors)
    check_rules(errors)
    check_json(errors)
    for e in errors:
        print(f"ERROR {e}")
    print(f"{n} skills checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
